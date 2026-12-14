# legacy-data-migration

> **Where the work is:** the pipeline code is in [`src/legacy_data_migration/pipeline.py`](src/legacy_data_migration/pipeline.py), one function per step. The notebook [`notebooks/01-explore.ipynb`](notebooks/01-explore.ipynb) imports those functions, runs them on the real files and shows what each step finds and changes. Read them side by side: the `.py` file is *how* it's done, the notebook is *what it does to the data*.

A pandas practice project, built like a small data migration. An occupational-health practice is moving to a new platform. Its data sits in two old systems that were never meant to work together. The goal: bring both into one clean dataset, set aside what can't be migrated, and **prove that nothing was lost**.

All data is fake and was generated for this exercise. Real occupational-health data is medical data and would never go in a public repo.

## The sources

| File | System | Format |
|---|---|---|
| `data/source/system_a_employees.csv` | practice software, one row per employee | `;`-separated, Latin-1, German column names, dates as `31.12.2024` |
| `data/source/system_b_visits.csv` | visit planner, one row per medical visit, employee details repeated on every visit | `,`-separated, UTF-8, English column names, ISO dates |

## Status

| Step | What | Status |
|---|---|---|
| 1 | Read both sources correctly | ✅ |
| 2 | Map to the target schema | ✅ |
| 3 | Clean the values | ✅ |
| 4 | Build one employee list (deduplicate) | ⬜ next |
| 5 | Link visits to employees, quarantine bad rows | ⬜ |
| 6 | Reconcile: prove nothing was lost | ⬜ |
| 7 | Tests | ⬜ |
| 8 | SQL equivalents of the key steps | ⬜ |

The full plan for each step is in [EXERCISE.md](EXERCISE.md).

## What the data looked like

Found while exploring (step 1):

- **File A (employees):** 303 rows. 3 exact duplicate rows. 6 missing birth dates and 2 invalid ones (`31.02.1985`, `00.00.0000`). Sex codes in mixed case, some missing. Last names in capitals or with stray spaces. Company names spelled in more than one way.
- **File B (visits):** 519 rows. 4 exact duplicate rows. Employee numbers written with leading zeros (`001272`, where file A has `1272`), some missing. Missing names, birth dates, companies and visit dates. 3 visits dated in the future. Visit types in mixed case, with stray spaces, and a few that are not one of the 4 valid types.

## What the pipeline does so far

1. **Read** each file with its own separator and encoding, every column as text first, so nothing is changed on the way in.
2. **Map** the columns of both systems to one set of target names, with one dictionary per source.
3. **Clean** names, codes, company names and dates:

| Fix | Values changed |
|---|---|
| File A last names (spaces, capitals) | 18 |
| File A sex codes (`w`/`m` → `W`/`M`) | 39 |
| File A company names (3 spellings mapped to the right one) | 4 |
| File B visit types (spaces, capitals) | 31 |

Dates become real dates. Invalid ones become empty (`NaT`) instead of stopping the run; they are handled in step 5, not dropped. Rows are not removed in this step: duplicates and people known under two spellings are handled in step 4.

## Run it

Needs [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run ruff check
```

The pipeline functions run from the notebook for now:

```python
from legacy_data_migration.pipeline import read_system_a, map_system_a, clean_system_a

employees = clean_system_a(map_system_a(read_system_a("../data/source/system_a_employees.csv")))
```

`uv run migrate` will run the whole chain once steps 4 to 6 are done.
