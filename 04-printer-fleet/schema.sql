-- Project 4: Printer Fleet & Supplies Tracker
-- A school district's managed print fleet: Xerox printers at school sites,
-- with service events, supply orders, and monthly page-count readings.
-- All sites, printers, and records are fictional sample data.

CREATE TABLE sites (
    site_id     INTEGER PRIMARY KEY,
    site_name   TEXT NOT NULL,
    city        TEXT NOT NULL,
    site_type   TEXT NOT NULL CHECK (site_type IN ('Elementary School','Middle School','High School','District Office'))
);

CREATE TABLE printers (
    printer_id    INTEGER PRIMARY KEY,
    site_id       INTEGER NOT NULL REFERENCES sites(site_id),
    model         TEXT NOT NULL CHECK (model IN ('Xerox VersaLink C505','Xerox AltaLink C8170')),
    serial_number TEXT UNIQUE NOT NULL,
    location      TEXT NOT NULL,
    install_date  DATE NOT NULL,
    status        TEXT NOT NULL CHECK (status IN ('Active','Retired'))
);

CREATE TABLE supplies (
    supply_id         INTEGER PRIMARY KEY,
    supply_name       TEXT NOT NULL,
    supply_type       TEXT NOT NULL CHECK (supply_type IN ('Toner Cartridge','Drum Unit','Fuser Assembly','Waste Container')),
    color             TEXT CHECK (color IN ('Black','Cyan','Magenta','Yellow')),
    compatible_model  TEXT NOT NULL,
    unit_cost         REAL NOT NULL CHECK (unit_cost >= 0),
    rated_yield_pages INTEGER NOT NULL CHECK (rated_yield_pages > 0)
);

CREATE TABLE service_events (
    event_id            INTEGER PRIMARY KEY,
    printer_id          INTEGER NOT NULL REFERENCES printers(printer_id),
    event_date          DATE NOT NULL,
    event_type          TEXT NOT NULL CHECK (event_type IN ('Toner Replacement','Drum Replacement','Fuser Replacement','Waste Container Replacement','Preventive Maintenance','Repair')),
    supply_id           INTEGER REFERENCES supplies(supply_id),
    technician          TEXT NOT NULL,
    page_count_at_event INTEGER NOT NULL,
    downtime_hours      REAL NOT NULL DEFAULT 0,
    notes               TEXT
);

CREATE TABLE supply_orders (
    order_id   INTEGER PRIMARY KEY,
    order_date DATE NOT NULL,
    supply_id  INTEGER NOT NULL REFERENCES supplies(supply_id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_cost  REAL NOT NULL,
    supplier   TEXT NOT NULL,
    status     TEXT NOT NULL CHECK (status IN ('Received','Pending','Cancelled'))
);

CREATE TABLE page_counts (
    reading_id       INTEGER PRIMARY KEY,
    printer_id       INTEGER NOT NULL REFERENCES printers(printer_id),
    reading_date     DATE NOT NULL,
    pages_this_month INTEGER NOT NULL,
    color_pages      INTEGER NOT NULL,
    mono_pages       INTEGER NOT NULL,
    total_meter      INTEGER NOT NULL
);

CREATE INDEX idx_printers_site ON printers(site_id);
CREATE INDEX idx_events_printer ON service_events(printer_id);
CREATE INDEX idx_events_date ON service_events(event_date);
CREATE INDEX idx_orders_supply ON supply_orders(supply_id);
CREATE INDEX idx_readings_printer ON page_counts(printer_id);
