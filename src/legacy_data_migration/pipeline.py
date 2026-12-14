"""Migrate the two legacy exports in data/source into data/output. See EXERCISE.md."""

import pandas as pd

#STEP 1

def read_system_a(path):
    employees = pd.read_csv(path, encoding ='latin-1', dtype=str, sep =';')
    return employees


def read_system_b(path):
    visits = pd.read_csv(path, dtype = {'employee_ref': 'Int64'})
    return visits

#STEP 2

mapper_employees = {
    'PersNr':'source_ref',
    'Nachname':'last_name',
    'Vorname':'first_name',
    'Geburtsdatum':'birth_date',
    'Geschlecht':'sex',
    'Firma':'company_name',
    'Abteilung':'department',
    'Eintritt':'hire_date'
}
mapper_visits = {
    'employee_ref':'source_ref',
    'company':'company_name'
}

def map_system_a(df):
    return df.rename(columns=mapper_employees, errors="raise")
def map_system_b(df):
    return df.rename(columns=mapper_visits, errors="raise")

#STEP 3

COMPANY_NAMES= {
    "Bayern Logistik Gmbh": "Bayern Logistik GmbH",
    "Alpen Pharma Gmbh": "Alpen Pharma GmbH",
    "Brauerei Ostend K.G.": "Brauerei Ostend KG",
}

def clean_text(s):
    return s.str.strip().str.title()

def clean_system_a(df):
    df = df.copy()
    df["source_ref"] = df["source_ref"].astype("Int64")
    df["last_name"] = clean_text(df["last_name"])
    df["first_name"] = clean_text(df["first_name"])
    df["sex"] = df["sex"].str.strip().str.upper()
    df["company_name"] = df["company_name"].str.strip().replace(COMPANY_NAMES)
    df["birth_date"] = pd.to_datetime(df["birth_date"], format="%d.%m.%Y", errors="coerce")
    df["hire_date"] = pd.to_datetime(df["hire_date"], format="%d.%m.%Y", errors="coerce")
    return df


def clean_system_b(df):
    df = df.copy()
    df["last_name"] = clean_text(df["last_name"])
    df["first_name"] = clean_text(df["first_name"])
    df["company_name"] = df["company_name"].str.strip().replace(COMPANY_NAMES)
    df["visit_type"] = clean_text(df["visit_type"])
    df["birth_date"] = pd.to_datetime(df["birth_date"], format="%Y-%m-%d", errors="coerce")
    df["visit_date"] = pd.to_datetime(df["visit_date"], format="%Y-%m-%d", errors="coerce")
    return df


def main() -> None:
    raise NotImplementedError("Steps 4-6 are not done yet. Run notebooks/01-explore.ipynb to see steps 1-3.")
