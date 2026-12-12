# The exercise: a legacy data migration with pandas

Practice for pandas, built like a real migration project. An occupational-health practice (a *Betriebsarzt* service in Munich) is moving to a new platform. Its data sits in two old systems that were never meant to work together. Your job is to bring both into one clean dataset and **prove that nothing was lost**.

All data is fake, generated for this exercise. Real occupational-health data is medical data and would never go in a public repo.

**How we work:** each step has a goal, the pandas tools to use, the traps in the data, and a "done when" list. You write the code; Claude reviews it. Each step ends with a commit.

| Step | What | Status |
|---|---|---|
| 1 | Read both sources correctly | ⬜ Next |
| 2 | Map to the target schema | ⬜ |
| 3 | Clean the values | ⬜ |
| 4 | Build one employee list (deduplicate) | ⬜ |
| 5 | Link visits to employees, quarantine bad rows | ⬜ |
| 6 | Reconcile: prove nothing was lost | ⬜ |
| 7 | Tests | ⬜ |
| 8 | README with the SQL equivalents | ⬜ |

---

## Project setup

```
legacy-data-migration/
├── data/source/system_a_employees.csv   # export from the old practice software
├── data/source/system_b_visits.csv      # export from the old visit planner
├── data/output/                         # what the pipeline writes; not committed
├── src/legacy_data_migration/pipeline.py
├── tests/
├── notebooks/                           # scratch space for exploring
├── README.md                            # how to run it, what it shows
└── EXERCISE.md                          # this file
```

```sh
uv sync                # install pandas, pytest, ruff
uv run migrate         # run the pipeline (pipeline.py: main)
uv run pytest          # run the tests
uv run ruff check      # lint
```

Explore first in a notebook (`notebooks/01-explore.ipynb`), then move the working code into functions in `pipeline.py`. One function per step keeps it testable.

---

## The sources

**System A: `system_a_employees.csv`** (the practice software). One row per employee.

| Column | Meaning |
|---|---|
| PersNr | employee number |
| Nachname, Vorname | last name, first name |
| Geburtsdatum | birth date |
| Geschlecht | sex (M, W, D) |
| Firma | client company |
| Abteilung | department |
| Eintritt | hire date |

**System B: `system_b_visits.csv`** (the visit planner). One row per medical visit. It repeats the employee's details on every visit, the way many old tools do.

| Column | Meaning |
|---|---|
| visit_id | visit number |
| employee_ref | the employee's number in system A |
| last_name, first_name, birth_date, company | employee details, copied per visit |
| visit_date | date of the visit |
| visit_type | Pflichtvorsorge, Angebotsvorsorge, Wunschvorsorge or Eignungsuntersuchung |
| doctor, result | who did the visit, and the outcome |

Neither system is documented beyond this. Finding out what is really in the files is part of the job.

## The target

Write these files to `data/output/` (CSV or Parquet, your choice):

- **companies**: `company_id`, `name`
- **employees**: `employee_id`, `source_ref` (the system A number, if any), `last_name`, `first_name`, `birth_date`, `sex`, `company_id`, `department`, `hire_date`
- **visits**: `visit_id`, `employee_id`, `visit_date`, `visit_type`, `doctor`, `result`
- **quarantine**: `source` (A or B), the original row, `reason`
- **reconciliation**: the report from step 6

Dates are real dates (`datetime64`), not strings. IDs are one consistent type.

---

## Step 1: Read both sources correctly

**Goal:** two DataFrames that hold exactly what is in the files, nothing lost or mangled.

**Tools:** `pd.read_csv` with `sep`, `encoding`, `dtype`. Then `df.info()`, `df.head()`, `df.dtypes`, `df.isna().sum()`, `df["col"].value_counts(dropna=False)`.

**Traps:** the two files don't use the same separator or encoding. Names with umlauts show you quickly whether the encoding is right. Numbers that start with zeros lose them if pandas reads them as integers. Read every column as text first (`dtype=str`) and convert on purpose later.

**Done when:**
- Both files load, and the row counts match `wc -l` minus the header.
- Names like Müller and Jürgen display correctly.
- You have written down, in the notebook, every problem you see in each column. This list drives steps 3 to 5.

## Step 2: Map to the target schema

**Goal:** both DataFrames use the target column names.

**Tools:** `df.rename(columns={...})`, selecting columns with `df[[...]]`.

**Traps:** keep the mapping in one dictionary per source, not spread through the code. In a real migration this mapping changes with every client, so it should be easy to find and edit.

**Done when:** each source has a function `map_system_a(df)` / `map_system_b(df)` that returns target column names only.

## Step 3: Clean the values

**Goal:** every column has one format.

**Tools:** `.str.strip()`, `.str.upper()` / `.str.title()`, `pd.to_datetime(..., format=..., errors="coerce")`, `.map()` or `.replace()` with a dictionary, `.str.zfill()` or `astype`.

**Traps:**
- Text has stray spaces and inconsistent capitals.
- The two systems write dates differently. Some dates are empty, and some are not real dates. `errors="coerce"` turns those into `NaT`: decide what happens to such rows, don't just let them vanish.
- Sex codes and visit types are not written consistently.
- The same company may be spelled in more than one way.
- The employee number looks different in each system.

**Done when:** `value_counts()` on sex, visit type and company shows only clean values, and you can say how many values each fix changed.

## Step 4: Build one employee list

**Goal:** one row per real person, with a new `employee_id`.

System A is the main source of employees. But system B also knows people, through the details copied on each visit, and some of them are not in system A at all.

**Tools:** `drop_duplicates`, `pd.merge` (try `how="outer"` with `indicator=True` to see who is in which source), `groupby(...).first()`.

**Traps:**
- Some rows are exact duplicates.
- The same person can be spelled differently between the systems. Think about what a fair matching key is, and what a match on name alone could get wrong.
- Not every visit carries an employee number.

**Done when:** you can answer: how many people came from A only, from B only, and from both? Every employee has exactly one `employee_id`.

## Step 5: Link visits to employees, quarantine bad rows

**Goal:** every visit points to an `employee_id`, or is in quarantine with a clear reason.

**Tools:** `pd.merge(..., how="left", validate="many_to_one")`, boolean masks, `pd.concat` to build the quarantine table.

**Traps:**
- Some visits point to nobody.
- Some visits have dates that can't be right, or no date.
- Some visit types are not one of the four known types.
- A merge that unexpectedly creates extra rows means your keys are not unique. `validate=` catches this for you.

**Done when:** `visits` and `quarantine` together hold every source visit once. No row is silently dropped.

## Step 6: Reconcile: prove nothing was lost

**Goal:** a short report anyone can check, the way a migration is signed off.

**Tools:** `groupby(...).agg(...)`, `len`, `assert`.

**Report at least:**
- Rows read per source = rows loaded + rows quarantined + duplicates removed, per table.
- Visits per company, source against target.
- Quarantine counts per reason.

Write it as a CSV and also print it at the end of `uv run migrate`. If the numbers don't add up, the pipeline should fail loudly (an `assert` or an exception), not finish quietly.

**Done when:** the run ends with the report, and the totals add up.

## Step 7: Tests

**Goal:** the tricky rules are pinned down with small, hand-made DataFrames, not the full files.

**Tools:** `pytest`, `pd.testing.assert_frame_equal`.

**Test at least:** date parsing (good, empty, impossible), the employee matching rule, and that a bad visit ends up in quarantine with the right reason.

**Done when:** `uv run pytest` and `uv run ruff check` pass.

## Step 8: README with the SQL equivalents

**Goal:** someone opening the repo understands it in two minutes.

**README covers:** the scenario in three sentences; how to run it; the data problems you found and how you handled each; the final reconciliation numbers. Then, for two or three steps (the deduplication, the visit linking and the reconciliation), the pandas code beside the SQL that does the same thing.

**Done when:** a stranger could clone it, run it and follow the README.
