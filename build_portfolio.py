#!/usr/bin/env python3
"""Build Jennifer Gober's sample database portfolio: 3 SQLite projects with
schemas, seed data, analysis queries, exported results, charts, and a dashboard."""
import csv
import json
import os
import random
import sqlite3
from datetime import date, timedelta

random.seed(42)
BASE = os.path.expanduser("~/workspace/database-portfolio")

# ---------------------------------------------------------------- helpers
def run_queries(db_path, queries, out_dir):
    """queries: list of (title, sql). Writes one CSV per query, returns results."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    results = []
    for i, (title, sql) in enumerate(queries, 1):
        rows = conn.execute(sql).fetchall()
        cols = rows[0].keys() if rows else []
        fname = f"q{i:02d}_{title.lower().replace(' ', '_').replace('/', '_')}.csv"
        with open(os.path.join(out_dir, fname), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rows:
                w.writerow([r[c] for c in cols])
        results.append({"title": title, "sql": sql.strip(),
                        "columns": list(cols),
                        "rows": [[r[c] for c in cols] for r in rows[:10]],
                        "csv": fname})
    conn.close()
    return results

def write_sql_files(out_dir, schema_sql, queries):
    with open(os.path.join(out_dir, "schema.sql"), "w") as f:
        f.write(schema_sql)
    with open(os.path.join(out_dir, "queries.sql"), "w") as f:
        for title, sql in queries:
            f.write(f"-- {title}\n{sql.strip()}\n\n")

def daterange(start, days):
    return start + timedelta(days=random.randint(0, days))

# ================================================================ PROJECT 1
def build_retail():
    out = os.path.join(BASE, "01-retail-sales")
    os.makedirs(os.path.join(out, "results"), exist_ok=True)
    schema = """-- Project 1: Retail Sales Database
-- A small e-commerce store: customers place orders for products.

CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    email         TEXT UNIQUE NOT NULL,
    city          TEXT,
    state         TEXT,
    signup_date   DATE NOT NULL
);

CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    unit_price    REAL NOT NULL CHECK (unit_price >= 0),
    unit_cost     REAL NOT NULL CHECK (unit_cost >= 0)
);

CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date    DATE NOT NULL,
    status        TEXT NOT NULL CHECK (status IN ('completed','shipped','pending','cancelled','returned'))
);

CREATE TABLE order_items (
    order_id      INTEGER NOT NULL REFERENCES orders(order_id),
    product_id    INTEGER NOT NULL REFERENCES products(product_id),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    REAL NOT NULL,
    PRIMARY KEY (order_id, product_id)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_items_product ON order_items(product_id);
"""
    db = os.path.join(out, "retail_sales.db")
    if os.path.exists(db):
        os.remove(db)
    conn = sqlite3.connect(db)
    conn.executescript(schema)

    first = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda","David","Elizabeth",
             "William","Barbara","Richard","Susan","Joseph","Jessica","Thomas","Sarah","Charles","Karen"]
    last = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
            "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin"]
    cities = [("Birmingham","AL"),("Huntsville","AL"),("Montgomery","AL"),("Mobile","AL"),("Tuscaloosa","AL"),
              ("Atlanta","GA"),("Nashville","TN"),("Memphis","TN"),("Jackson","MS"),("Charlotte","NC")]
    customers = []
    for i in range(1, 121):
        fn, ln = random.choice(first), random.choice(last)
        city, st = random.choice(cities)
        customers.append((i, fn, ln, f"{fn.lower()}.{ln.lower()}{i}@example.com", city, st,
                          str(daterange(date(2024,1,1), 700))))
    conn.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?)", customers)

    catalog = [
        ("Wireless Headphones","Electronics",79.99,42.00),("Bluetooth Speaker","Electronics",49.99,26.50),
        ("USB-C Charging Cable","Electronics",12.99,4.20),("Laptop Stand","Electronics",39.99,18.75),
        ("Mechanical Keyboard","Electronics",89.99,47.00),("Coffee Maker","Home & Kitchen",59.99,31.00),
        ("Cast Iron Skillet","Home & Kitchen",34.99,16.40),("Air Fryer","Home & Kitchen",99.99,55.00),
        ("Knife Set","Home & Kitchen",64.99,33.25),("Throw Blanket","Home & Kitchen",24.99,10.80),
        ("Running Shoes","Apparel",119.99,62.00),("Denim Jacket","Apparel",69.99,34.50),
        ("Cotton T-Shirt","Apparel",19.99,7.60),("Winter Gloves","Apparel",14.99,5.90),
        ("Yoga Mat","Fitness",29.99,12.30),("Dumbbell Set 20lb","Fitness",54.99,28.00),
        ("Resistance Bands","Fitness",16.99,6.40),("Water Bottle 32oz","Fitness",21.99,8.90),
        ("Notebook 3-Pack","Office",11.99,4.10),("Desk Lamp","Office",44.99,21.00),
        ("Ergonomic Chair","Office",249.99,138.00),("Monitor Arm","Office",79.99,39.50),
        ("Board Game","Toys & Games",39.99,18.20),("Puzzle 1000pc","Toys & Games",17.99,7.00),
        ("Building Block Set","Toys & Games",59.99,29.90),
    ]
    products = [(i+1, n, c, p, co) for i, (n, c, p, co) in enumerate(catalog)]
    conn.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    orders, items = [], []
    oid = 1
    for _ in range(650):
        cid = random.randint(1, 120)
        odate = daterange(date(2025,1,1), 330)
        status = random.choices(["completed","shipped","pending","cancelled","returned"],
                                weights=[70,12,8,5,5])[0]
        orders.append((oid, cid, str(odate), status))
        for pid in random.sample(range(1, 26), random.randint(1, 4)):
            price = products[pid-1][3]
            items.append((oid, pid, random.randint(1, 3), price))
        oid += 1
    conn.executemany("INSERT INTO orders VALUES (?,?,?,?)", orders)
    conn.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)
    conn.commit(); conn.close()

    queries = [
        ("Monthly revenue trend", """
            SELECT strftime('%Y-%m', o.order_date) AS month,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
            FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY month ORDER BY month;"""),
        ("Top 10 customers by spend", """
            SELECT c.customer_id, c.first_name || ' ' || c.last_name AS customer,
                   c.city, c.state,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spent
            FROM customers c
            JOIN orders o ON o.customer_id = c.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY c.customer_id ORDER BY total_spent DESC LIMIT 10;"""),
        ("Revenue and margin by category", """
            SELECT p.category,
                   SUM(oi.quantity) AS units_sold,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue,
                   ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost)), 2) AS gross_profit,
                   ROUND(100.0 * SUM(oi.quantity * (oi.unit_price - p.unit_cost))
                         / SUM(oi.quantity * oi.unit_price), 1) AS margin_pct
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            JOIN orders o ON o.order_id = oi.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY p.category ORDER BY revenue DESC;"""),
        ("Best-selling products", """
            SELECT p.product_name, p.category,
                   SUM(oi.quantity) AS units_sold,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            JOIN orders o ON o.order_id = oi.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY p.product_id ORDER BY units_sold DESC LIMIT 10;"""),
        ("Order status breakdown", """
            SELECT status, COUNT(*) AS orders,
                   ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS pct_of_orders
            FROM orders GROUP BY status ORDER BY orders DESC;"""),
        ("Repeat vs one-time customers", """
            SELECT CASE WHEN order_count = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
                   COUNT(*) AS customers,
                   ROUND(AVG(total_spent), 2) AS avg_spend
            FROM (
                SELECT c.customer_id, COUNT(DISTINCT o.order_id) AS order_count,
                       SUM(oi.quantity * oi.unit_price) AS total_spent
                FROM customers c
                JOIN orders o ON o.customer_id = c.customer_id
                JOIN order_items oi ON oi.order_id = o.order_id
                WHERE o.status IN ('completed','shipped')
                GROUP BY c.customer_id
            )
            GROUP BY customer_type;"""),
        ("Average order value by state", """
            SELECT c.state,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
            FROM customers c
            JOIN orders o ON o.customer_id = c.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY c.state ORDER BY avg_order_value DESC;"""),
    ]
    write_sql_files(out, schema, queries)
    results = run_queries(db, queries, os.path.join(out, "results"))
    return {"name": "Retail Sales Database", "dir": "01-retail-sales",
            "blurb": "An e-commerce store with 120 customers, 25 products, 650 orders and ~1,600 line items. "
                     "Analysis covers revenue trends, customer value, category margins, and repeat-buyer behavior.",
            "tables": ["customers", "products", "orders", "order_items"], "queries": results}

# ================================================================ PROJECT 2
def build_clinic():
    out = os.path.join(BASE, "02-clinic-appointments")
    os.makedirs(os.path.join(out, "results"), exist_ok=True)
    schema = """-- Project 2: Clinic Appointments Database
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
"""
    db = os.path.join(out, "clinic_appointments.db")
    if os.path.exists(db):
        os.remove(db)
    conn = sqlite3.connect(db)
    conn.executescript(schema)

    first = ["Emma","Olivia","Ava","Sophia","Isabella","Mia","Charlotte","Amelia","Harper","Evelyn",
             "Liam","Noah","Oliver","Elijah","James","William","Benjamin","Lucas","Henry","Alexander"]
    last = ["Thompson","White","Lopez","Clark","Lewis","Robinson","Walker","Young","Allen","King",
            "Wright","Scott","Torres","Nguyen","Hill","Adams","Nelson","Baker","Hall","Rivera"]
    insurers = ["Blue Cross","Aetna","Cigna","UnitedHealthcare","Medicare","Medicaid","Self-Pay"]
    patients = []
    for i in range(1, 201):
        dob = date(random.randint(1940, 2015), random.randint(1,12), random.randint(1,28))
        patients.append((i, random.choice(first), random.choice(last), str(dob),
                         random.choice(["F","M","F","M","Other"]), random.choice(insurers)))
    conn.executemany("INSERT INTO patients VALUES (?,?,?,?,?,?)", patients)

    providers = [
        (1,"Dr. Sarah Mitchell","Family Medicine","Riverside Clinic"),
        (2,"Dr. James Carter","Internal Medicine","Riverside Clinic"),
        (3,"Dr. Priya Patel","Pediatrics","Riverside Clinic"),
        (4,"Dr. Michael Brooks","Cardiology","Heart & Vascular Center"),
        (5,"Dr. Emily Nguyen","Dermatology","Riverside Clinic"),
        (6,"Dr. David Okafor","Orthopedics","Bone & Joint Center"),
        (7,"Dr. Laura Simmons","Family Medicine","Northside Clinic"),
        (8,"Dr. Robert Hayes","Internal Medicine","Northside Clinic"),
    ]
    conn.executemany("INSERT INTO providers VALUES (?,?,?,?)", providers)

    appts = []
    times = ["08:00","08:30","09:00","09:30","10:00","10:30","11:00","13:00","13:30","14:00","14:30","15:00","15:30"]
    for aid in range(1, 901):
        adate = daterange(date(2025,1,1), 330)
        status = "Scheduled" if adate > date(2025,11,27) else random.choices(
            ["Completed","No-Show","Cancelled"], weights=[82,10,8])[0]
        appts.append((aid, random.randint(1,200), random.randint(1,8), str(adate),
                      random.choice(times),
                      random.choices(["New Patient","Follow-up","Lab Work","Imaging","Telehealth"],
                                     weights=[15,45,20,8,12])[0],
                      status, random.choice([15,20,30,30,45,60])))
    conn.executemany("INSERT INTO appointments VALUES (?,?,?,?,?,?,?,?)", appts)
    conn.commit(); conn.close()

    queries = [
        ("No-show rate by provider", """
            SELECT p.full_name AS provider, p.specialty,
                   COUNT(*) AS total_appts,
                   SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
                   ROUND(100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS no_show_pct
            FROM appointments a JOIN providers p ON p.provider_id = a.provider_id
            WHERE a.status != 'Scheduled'
            GROUP BY p.provider_id ORDER BY no_show_pct DESC;"""),
        ("Appointments by visit type", """
            SELECT visit_type, COUNT(*) AS appointments,
                   ROUND(AVG(duration_min), 1) AS avg_duration_min
            FROM appointments GROUP BY visit_type ORDER BY appointments DESC;"""),
        ("Busiest days of the week", """
            SELECT CASE CAST(strftime('%w', appt_date) AS INTEGER)
                       WHEN 0 THEN 'Sunday' WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
                       WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday'
                       ELSE 'Saturday' END AS day_of_week,
                   COUNT(*) AS appointments
            FROM appointments GROUP BY day_of_week ORDER BY appointments DESC;"""),
        ("Monthly appointment volume", """
            SELECT strftime('%Y-%m', appt_date) AS month,
                   COUNT(*) AS appointments,
                   SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed,
                   SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows
            FROM appointments GROUP BY month ORDER BY month;"""),
        ("Patients with most visits", """
            SELECT pt.patient_id, pt.first_name || ' ' || pt.last_name AS patient,
                   pt.insurance, COUNT(*) AS visits
            FROM appointments a JOIN patients pt ON pt.patient_id = a.patient_id
            WHERE a.status = 'Completed'
            GROUP BY pt.patient_id ORDER BY visits DESC LIMIT 10;"""),
        ("No-show rate by insurance", """
            SELECT pt.insurance,
                   COUNT(*) AS total_appts,
                   ROUND(100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS no_show_pct
            FROM appointments a JOIN patients pt ON pt.patient_id = a.patient_id
            WHERE a.status != 'Scheduled'
            GROUP BY pt.insurance ORDER BY no_show_pct DESC;"""),
        ("Provider workload by clinic", """
            SELECT p.clinic, p.specialty, COUNT(*) AS appointments,
                   ROUND(SUM(a.duration_min) / 60.0, 1) AS scheduled_hours
            FROM appointments a JOIN providers p ON p.provider_id = a.provider_id
            GROUP BY p.clinic, p.specialty ORDER BY appointments DESC;"""),
    ]
    write_sql_files(out, schema, queries)
    results = run_queries(db, queries, os.path.join(out, "results"))
    return {"name": "Clinic Appointments Database", "dir": "02-clinic-appointments",
            "blurb": "An outpatient clinic with 200 fictional patients, 8 providers, and 900 appointments. "
                     "Analysis covers no-show patterns, provider workload, visit mix, and scheduling trends.",
            "tables": ["patients", "providers", "appointments"], "queries": results}

# ================================================================ PROJECT 3
def build_it():
    out = os.path.join(BASE, "03-it-support-tickets")
    os.makedirs(os.path.join(out, "results"), exist_ok=True)
    schema = """-- Project 3: IT Support Ticket Database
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
"""
    db = os.path.join(out, "it_support_tickets.db")
    if os.path.exists(db):
        os.remove(db)
    conn = sqlite3.connect(db)
    conn.executescript(schema)

    first = ["Alex","Jordan","Taylor","Morgan","Casey","Riley","Jamie","Avery","Quinn","Skyler",
             "Dakota","Reese","Parker","Cameron","Devon","Emerson","Finley","Harley","Jules","Kai"]
    last = ["Nguyen","Patel","Kim","Garcia","Smith","Johnson","Brown","Lee","Wilson","Taylor",
            "Moore","Clark","Lewis","Walker","Hall","Allen","Young","King","Wright","Scott"]
    depts = ["Finance","HR","Operations","Sales","Marketing","Engineering","Customer Service","Administration"]
    locs = ["Birmingham HQ","Huntsville Office","Montgomery Office","Remote"]
    employees = [(i, f"{random.choice(first)} {random.choice(last)}", random.choice(depts), random.choice(locs))
                 for i in range(1, 81)]
    conn.executemany("INSERT INTO employees VALUES (?,?,?,?)", employees)

    techs = [(1,"Marcus Reed","Desktop Support"),(2,"Tanya Brooks","Desktop Support"),
             (3,"Chris Dalton","Network Operations"),(4,"Priya Shah","Network Operations"),
             (5,"Jordan Ellis","Systems"),(6,"Sam Whitaker","Systems")]
    conn.executemany("INSERT INTO technicians VALUES (?,?,?)", techs)

    assets = []
    models = [("Printer","Xerox VersaLink C405"),("Printer","Xerox AltaLink B8145"),
              ("Printer","HP LaserJet Pro M404"),("Laptop","Dell Latitude 5440"),
              ("Laptop","Lenovo ThinkPad T14"),("Desktop","Dell OptiPlex 7010"),
              ("Monitor","Dell P2422H"),("Phone","iPhone 14"),("Tablet","iPad 10th Gen"),
              ("Network","Cisco Catalyst Switch")]
    for i in range(1, 61):
        t, m = random.choice(models)
        assets.append((i, t, m, random.choice(locs), str(daterange(date(2022,1,1), 1000))))
    conn.executemany("INSERT INTO assets VALUES (?,?,?,?,?)", assets)

    tickets = []
    for tid in range(1, 551):
        opened = daterange(date(2025,1,1), 330)
        status = random.choices(["Closed","Resolved","In Progress","Open"], weights=[62,18,12,8])[0]
        closed = None
        if status in ("Closed","Resolved"):
            closed = str(opened + timedelta(days=random.randint(0, 9)))
        tickets.append((tid, random.randint(1,80),
                        random.randint(1,6) if status != "Open" else None,
                        random.randint(1,60) if random.random() < 0.7 else None,
                        random.choices(["Printer","Hardware","Software","Network","Account Access","Email"],
                                       weights=[22,20,18,15,13,12])[0],
                        random.choices(["Low","Medium","High","Critical"], weights=[35,40,18,7])[0],
                        str(opened), closed, status))
    conn.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?,?)", tickets)
    conn.commit(); conn.close()

    queries = [
        ("Tickets by category", """
            SELECT category, COUNT(*) AS tickets,
                   ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 1) AS pct
            FROM tickets GROUP BY category ORDER BY tickets DESC;"""),
        ("Average resolution time by priority", """
            SELECT priority,
                   COUNT(*) AS resolved_tickets,
                   ROUND(AVG(julianday(closed_date) - julianday(opened_date)), 1) AS avg_days_to_close
            FROM tickets WHERE closed_date IS NOT NULL
            GROUP BY priority
            ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;"""),
        ("Technician workload and speed", """
            SELECT t.full_name AS technician, t.team,
                   COUNT(*) AS tickets_handled,
                   SUM(CASE WHEN tk.closed_date IS NOT NULL THEN 1 ELSE 0 END) AS resolved,
                   ROUND(AVG(julianday(tk.closed_date) - julianday(tk.opened_date)), 1) AS avg_days_to_close
            FROM tickets tk JOIN technicians t ON t.technician_id = tk.technician_id
            GROUP BY t.technician_id ORDER BY tickets_handled DESC;"""),
        ("Monthly ticket volume", """
            SELECT strftime('%Y-%m', opened_date) AS month, COUNT(*) AS tickets_opened
            FROM tickets GROUP BY month ORDER BY month;"""),
        ("Most troublesome assets", """
            SELECT a.asset_type, a.make_model, a.location, COUNT(*) AS tickets
            FROM tickets tk JOIN assets a ON a.asset_id = tk.asset_id
            GROUP BY a.asset_id ORDER BY tickets DESC LIMIT 10;"""),
        ("Tickets by department", """
            SELECT e.department, COUNT(*) AS tickets,
                   SUM(CASE WHEN tk.status IN ('Open','In Progress') THEN 1 ELSE 0 END) AS still_open
            FROM tickets tk JOIN employees e ON e.employee_id = tk.employee_id
            GROUP BY e.department ORDER BY tickets DESC;"""),
        ("Open backlog by priority", """
            SELECT priority, COUNT(*) AS open_tickets,
                   ROUND(AVG(julianday('2025-11-27') - julianday(opened_date)), 0) AS avg_days_open
            FROM tickets WHERE status IN ('Open','In Progress')
            GROUP BY priority
            ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;"""),
    ]
    write_sql_files(out, schema, queries)
    results = run_queries(db, queries, os.path.join(out, "results"))
    return {"name": "IT Support Ticket Database", "dir": "03-it-support-tickets",
            "blurb": "An internal IT help desk with 80 employees, 6 technicians, 60 tracked assets, and 550 tickets. "
                     "Analysis covers ticket mix, resolution times, technician workload, and problem assets.",
            "tables": ["employees", "technicians", "assets", "tickets"], "queries": results}

# ================================================================ DASHBOARD
def build_dashboard(projects):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    dash = os.path.join(BASE, "dashboard")
    os.makedirs(dash, exist_ok=True)
    chart_files = []

    def bar_chart(title, labels, values, fname, ylabel=""):
        fig, ax = plt.subplots(figsize=(7, 3.6))
        ax.bar(labels, values, color="#4C78A8")
        ax.set_title(title, fontsize=11)
        ax.set_ylabel(ylabel)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        fig.tight_layout()
        path = os.path.join(dash, fname)
        fig.savefig(path, dpi=130)
        plt.close(fig)
        chart_files.append(fname)

    # Retail: monthly revenue (q1), category revenue (q3)
    q = projects[0]["queries"][0]["rows"]
    bar_chart("Retail — Monthly Revenue", [r[0] for r in q], [r[2] for r in q], "retail_monthly_revenue.png", "Revenue ($)")
    q = projects[0]["queries"][2]["rows"]
    bar_chart("Retail — Revenue by Category", [r[0] for r in q], [r[2] for r in q], "retail_category_revenue.png", "Revenue ($)")
    # Clinic: no-show by provider (q1), monthly volume (q4)
    q = projects[1]["queries"][0]["rows"]
    bar_chart("Clinic — No-Show % by Provider", [r[0].replace("Dr. ","") for r in q], [r[4] for r in q], "clinic_noshow.png", "No-show %")
    q = projects[1]["queries"][3]["rows"]
    bar_chart("Clinic — Monthly Appointments", [r[0] for r in q], [r[1] for r in q], "clinic_monthly.png", "Appointments")
    # IT: category (q1), monthly volume (q4)
    q = projects[2]["queries"][0]["rows"]
    bar_chart("IT Help Desk — Tickets by Category", [r[0] for r in q], [r[1] for r in q], "it_category.png", "Tickets")
    q = projects[2]["queries"][3]["rows"]
    bar_chart("IT Help Desk — Monthly Ticket Volume", [r[0] for r in q], [r[1] for r in q], "it_monthly.png", "Tickets opened")

    def table_html(result):
        head = "".join(f"<th>{c}</th>" for c in result["columns"])
        body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in result["rows"])
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"

    sections = []
    chart_map = {0: ["retail_monthly_revenue.png","retail_category_revenue.png"],
                 1: ["clinic_noshow.png","clinic_monthly.png"],
                 2: ["it_category.png","it_monthly.png"]}
    for i, p in enumerate(projects):
        imgs = "".join(f'<img src="{c}" alt="{c}">' for c in chart_map[i])
        qhtml = "".join(
            f"<h3>{r['title']}</h3><pre>{r['sql']}</pre>{table_html(r)}"
            f"<p class='csv'>Full results: {p['dir']}/results/{r['csv']}</p>"
            for r in p["queries"])
        sections.append(f"<section><h2>Project {i+1}: {p['name']}</h2><p>{p['blurb']}</p>"
                        f"<p><strong>Tables:</strong> {', '.join(p['tables'])}</p>{imgs}{qhtml}</section>")

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Jennifer Gober — Database Portfolio</title>
<style>
 body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem auto; max-width: 900px; padding: 0 1rem; color: #222; }}
 h1 {{ border-bottom: 3px solid #4C78A8; padding-bottom: .4rem; }}
 h2 {{ color: #2f4b6e; margin-top: 2.5rem; }}
 pre {{ background: #f4f6f8; padding: .8rem; overflow-x: auto; font-size: .82rem; border-radius: 6px; }}
 table {{ border-collapse: collapse; margin: .5rem 0 1rem; font-size: .88rem; }}
 th, td {{ border: 1px solid #ccd3da; padding: .35rem .6rem; text-align: left; }}
 th {{ background: #eef2f6; }}
 img {{ max-width: 100%; margin: .6rem 0; border: 1px solid #e2e6ea; border-radius: 6px; }}
 .csv {{ color: #666; font-size: .8rem; }}
</style></head><body>
<h1>Jennifer Gober — Database Portfolio</h1>
<p>Three sample database projects built with SQLite and SQL. Each project includes a schema,
seeded sample data, analysis queries, exported CSV results, and charts. All data is fictional.</p>
{''.join(sections)}
</body></html>"""
    with open(os.path.join(dash, "index.html"), "w") as f:
        f.write(html)
    return chart_files

def build_readme(projects):
    lines = ["# Jennifer Gober — Database Portfolio", "",
             "Three sample database projects demonstrating SQL database design, data modeling,",
             "and analysis. Built with SQLite; every project runs with any SQLite tool",
             "(DB Browser for SQLite, the `sqlite3` CLI, or Python). All data is fictional sample data.", ""]
    skills = ["Relational schema design with primary/foreign keys, CHECK constraints, and indexes",
              "SQL joins, aggregation, GROUP BY, CASE expressions, subqueries, and date functions",
              "Data cleaning and realistic seed-data generation",
              "Translating business questions into queries (revenue, no-shows, resolution times)",
              "Exporting results to CSV and building visual dashboards"]
    lines += ["## Skills demonstrated", ""] + [f"- {s}" for s in skills] + [""]
    for i, p in enumerate(projects, 1):
        lines += [f"## Project {i}: {p['name']}", "", p["blurb"], "",
                  f"- **Folder:** `{p['dir']}/`",
                  f"- **Tables:** {', '.join(p['tables'])}",
                  "- **Files:** `schema.sql`, `queries.sql`, the `.db` database, and `results/` (one CSV per query)", ""]
        lines.append("**Questions answered:**")
        lines += [f"- {q['title']}" for q in p["queries"]] + [""]
    lines += ["## Dashboard", "",
              "Open `dashboard/index.html` in a browser for charts and query results for all three projects.", "",
              "## How to run", "",
              "```bash",
              "sqlite3 01-retail-sales/retail_sales.db < 01-retail-sales/queries.sql",
              "```", "",
              "Or open any `.db` file in DB Browser for SQLite and run the queries from `queries.sql`.", ""]
    with open(os.path.join(BASE, "README.md"), "w") as f:
        f.write("\n".join(lines))

if __name__ == "__main__":
    projects = [build_retail(), build_clinic(), build_it()]
    charts = build_dashboard(projects)
    build_readme(projects)
    print(json.dumps({"projects": [p["name"] for p in projects], "charts": charts}, indent=2))
