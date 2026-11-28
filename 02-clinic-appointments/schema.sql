-- Project 2: Clinic Appointments Database
-- A small outpatient clinic: patients book appointments with providers.
-- All names and records are fictional sample data.

CREATE TABLE patients (
    patient_id    INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    gender        TEXT CHECK (gender IN ('F','M','Other')),
    insurance     TEXT
);

CREATE TABLE providers (
    provider_id   INTEGER PRIMARY KEY,
    full_name     TEXT NOT NULL,
    specialty     TEXT NOT NULL,
    clinic        TEXT NOT NULL
);

CREATE TABLE appointments (
    appointment_id INTEGER PRIMARY KEY,
    patient_id     INTEGER NOT NULL REFERENCES patients(patient_id),
    provider_id    INTEGER NOT NULL REFERENCES providers(provider_id),
    appt_date      DATE NOT NULL,
    appt_time      TEXT NOT NULL,
    visit_type     TEXT NOT NULL CHECK (visit_type IN ('New Patient','Follow-up','Lab Work','Imaging','Telehealth')),
    status         TEXT NOT NULL CHECK (status IN ('Completed','No-Show','Cancelled','Scheduled')),
    duration_min   INTEGER
);

CREATE INDEX idx_appt_patient ON appointments(patient_id);
CREATE INDEX idx_appt_provider ON appointments(provider_id);
CREATE INDEX idx_appt_date ON appointments(appt_date);
