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



def main() -> None:
    raise NotImplementedError("Start with step 1 in EXERCISE.md.")
