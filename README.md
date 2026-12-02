# Jennifer Gober — Database Portfolio

Four sample database projects demonstrating SQL database design, data modeling,
and analysis. Built with SQLite; every project runs with any SQLite tool
(DB Browser for SQLite, the `sqlite3` CLI, or Python). All data is fictional sample data.

## Skills demonstrated

- Relational schema design with primary/foreign keys, CHECK constraints, and indexes
- SQL joins, aggregation, GROUP BY, CASE expressions, subqueries, and date functions
- Data cleaning and realistic seed-data generation
- Translating business questions into queries (revenue, no-shows, resolution times, cost per page)
- Exporting results to CSV and building visual dashboards

## Project 1: Retail Sales Database

An e-commerce store with 120 customers, 25 products, 650 orders and ~1,600 line items. Analysis covers revenue trends, customer value, category margins, and repeat-buyer behavior.

- **Folder:** `01-retail-sales/`
- **Tables:** customers, products, orders, order_items
- **Files:** `schema.sql`, `queries.sql`, the `.db` database, and `results/` (one CSV per query)

**Questions answered:**
- Monthly revenue trend
- Top 10 customers by spend
- Revenue and margin by category
- Best-selling products
- Order status breakdown
- Repeat vs one-time customers
- Average order value by state

## Project 2: Clinic Appointments Database

An outpatient clinic with 200 fictional patients, 8 providers, and 900 appointments. Analysis covers no-show patterns, provider workload, visit mix, and scheduling trends.

- **Folder:** `02-clinic-appointments/`
- **Tables:** patients, providers, appointments
- **Files:** `schema.sql`, `queries.sql`, the `.db` database, and `results/` (one CSV per query)

**Questions answered:**
- No-show rate by provider
- Appointments by visit type
- Busiest days of the week
- Monthly appointment volume
- Patients with most visits
- No-show rate by insurance
- Provider workload by clinic

## Project 3: IT Support Ticket Database

An internal IT help desk with 80 employees, 6 technicians, 60 tracked assets, and 550 tickets. Analysis covers ticket mix, resolution times, technician workload, and problem assets.

- **Folder:** `03-it-support-tickets/`
- **Tables:** employees, technicians, assets, tickets
- **Files:** `schema.sql`, `queries.sql`, the `.db` database, and `results/` (one CSV per query)

**Questions answered:**
- Tickets by category
- Average resolution time by priority
- Technician workload and speed
- Monthly ticket volume
- Most troublesome assets
- Tickets by department
- Open backlog by priority

## Project 4: Printer Fleet & Supplies Tracker

A school district's managed print fleet: 40 Xerox VersaLink C505 and AltaLink C8170 printers across 8 school sites, with 482 service events, 140 supply orders, and 480 monthly page-count readings. Analysis covers cost per printer, toner usage, parts replacement frequency, downtime, and cost per page by site.

- **Folder:** `04-printer-fleet/`
- **Tables:** sites, printers, supplies, service_events, supply_orders, page_counts
- **Files:** `schema.sql`, `queries.sql`, the `.db` database, and `results/` (one CSV per query)

**Questions answered:**
- Total cost per printer
- Service events by model
- Toner usage by color
- Parts replacement frequency
- Monthly service volume and downtime
- Cost per page by site
- Printers due for service soon

## Dashboard

Open `dashboard/index.html` in a browser for charts and query results for all four projects.

## How to run

```bash
sqlite3 01-retail-sales/retail_sales.db < 01-retail-sales/queries.sql
```

Or open any `.db` file in DB Browser for SQLite and run the queries from `queries.sql`.

## Note on databases and charts

The SQLite `.db` files and chart `.png` images are included in this repository, so the
projects and dashboard work as-is. They are also generated files: run
`python3 build_portfolio.py` to recreate all four databases, the CSV results, the charts,
and the dashboard locally.