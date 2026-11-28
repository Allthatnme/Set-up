-- Project 3: IT Support Ticket Database
-- An internal IT help desk: employees open tickets about devices and software.

CREATE TABLE employees (
    employee_id   INTEGER PRIMARY KEY,
    full_name     TEXT NOT NULL,
    department    TEXT NOT NULL,
    location      TEXT NOT NULL
);

CREATE TABLE technicians (
    technician_id INTEGER PRIMARY KEY,
    full_name     TEXT NOT NULL,
    team          TEXT NOT NULL
);

CREATE TABLE assets (
    asset_id      INTEGER PRIMARY KEY,
    asset_type    TEXT NOT NULL,
    make_model    TEXT NOT NULL,
    location      TEXT NOT NULL,
    purchase_date DATE
);

CREATE TABLE tickets (
    ticket_id     INTEGER PRIMARY KEY,
    employee_id   INTEGER NOT NULL REFERENCES employees(employee_id),
    technician_id INTEGER REFERENCES technicians(technician_id),
    asset_id      INTEGER REFERENCES assets(asset_id),
    category      TEXT NOT NULL CHECK (category IN ('Printer','Hardware','Software','Network','Account Access','Email')),
    priority      TEXT NOT NULL CHECK (priority IN ('Low','Medium','High','Critical')),
    opened_date   DATE NOT NULL,
    closed_date   DATE,
    status        TEXT NOT NULL CHECK (status IN ('Open','In Progress','Resolved','Closed'))
);

CREATE INDEX idx_tickets_status ON tickets(status);
CREATE INDEX idx_tickets_category ON tickets(category);
CREATE INDEX idx_tickets_opened ON tickets(opened_date);
