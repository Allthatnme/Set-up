-- Total cost per printer
SELECT p.printer_id, p.model, s.site_name, p.location,
                   COUNT(DISTINCT se.event_id) AS service_events,
                   ROUND(SUM(COALESCE(sup.unit_cost, 0)), 2) AS total_supply_cost,
                   (SELECT SUM(pages_this_month) FROM page_counts
                    WHERE printer_id = p.printer_id) AS pages_printed
            FROM printers p
            JOIN sites s ON s.site_id = p.site_id
            LEFT JOIN service_events se ON se.printer_id = p.printer_id
            LEFT JOIN supplies sup ON sup.supply_id = se.supply_id
            GROUP BY p.printer_id ORDER BY total_supply_cost DESC LIMIT 10;

-- Service events by model
SELECT p.model,
                   COUNT(DISTINCT p.printer_id) AS printers,
                   COUNT(se.event_id) AS service_events,
                   ROUND(COUNT(se.event_id) * 1.0 / COUNT(DISTINCT p.printer_id), 1) AS events_per_printer,
                   ROUND(SUM(COALESCE(sup.unit_cost, 0)), 2) AS total_supply_cost,
                   ROUND(SUM(se.downtime_hours), 1) AS downtime_hours
            FROM printers p
            LEFT JOIN service_events se ON se.printer_id = p.printer_id
            LEFT JOIN supplies sup ON sup.supply_id = se.supply_id
            GROUP BY p.model ORDER BY service_events DESC;

-- Toner usage by color
SELECT sup.color,
                   COUNT(*) AS cartridges_replaced,
                   ROUND(SUM(sup.unit_cost), 2) AS total_cost,
                   ROUND(AVG(sup.unit_cost), 2) AS avg_cartridge_cost
            FROM service_events se
            JOIN supplies sup ON sup.supply_id = se.supply_id
            WHERE sup.supply_type = 'Toner Cartridge'
            GROUP BY sup.color ORDER BY cartridges_replaced DESC;

-- Parts replacement frequency
SELECT supply_type, color,
                   COUNT(*) AS replacements,
                   ROUND(AVG(pages_between), 0) AS avg_pages_between_replacements,
                   ROUND(AVG(rated_yield_pages), 0) AS avg_rated_yield
            FROM (
                SELECT sup.supply_type, sup.color, sup.rated_yield_pages,
                       se.page_count_at_event - LAG(se.page_count_at_event) OVER (
                           PARTITION BY se.printer_id, se.supply_id
                           ORDER BY se.event_date) AS pages_between
                FROM service_events se
                JOIN supplies sup ON sup.supply_id = se.supply_id
                WHERE se.supply_id IS NOT NULL
            )
            WHERE pages_between IS NOT NULL
            GROUP BY supply_type, color
            ORDER BY replacements DESC;

-- Monthly service volume and downtime
SELECT strftime('%Y-%m', se.event_date) AS month,
                   COUNT(*) AS service_events,
                   ROUND(SUM(se.downtime_hours), 1) AS downtime_hours,
                   ROUND(SUM(COALESCE(sup.unit_cost, 0)), 2) AS supply_cost
            FROM service_events se
            LEFT JOIN supplies sup ON sup.supply_id = se.supply_id
            GROUP BY month ORDER BY month;

-- Cost per page by site
SELECT s.site_name, s.site_type,
                   COUNT(DISTINCT p.printer_id) AS printers,
                   (SELECT SUM(pc.pages_this_month) FROM page_counts pc
                    JOIN printers p2 ON p2.printer_id = pc.printer_id
                    WHERE p2.site_id = s.site_id) AS total_pages,
                   ROUND(SUM(COALESCE(sup.unit_cost, 0)), 2) AS total_supply_cost,
                   ROUND(SUM(COALESCE(sup.unit_cost, 0)) /
                         (SELECT SUM(pc.pages_this_month) FROM page_counts pc
                          JOIN printers p2 ON p2.printer_id = pc.printer_id
                          WHERE p2.site_id = s.site_id), 4) AS cost_per_page
            FROM sites s
            JOIN printers p ON p.site_id = s.site_id
            LEFT JOIN service_events se ON se.printer_id = p.printer_id
            LEFT JOIN supplies sup ON sup.supply_id = se.supply_id
            GROUP BY s.site_id ORDER BY cost_per_page DESC;

-- Printers due for service soon
WITH last_toner AS (
                SELECT printer_id, MAX(page_count_at_event) AS last_meter
                FROM service_events
                WHERE event_type = 'Toner Replacement'
                  AND supply_id IN (SELECT supply_id FROM supplies WHERE color = 'Black')
                GROUP BY printer_id
            ),
            current_meter AS (
                SELECT printer_id, MAX(total_meter) AS meter,
                       MIN(total_meter - pages_this_month) AS start_meter
                FROM page_counts GROUP BY printer_id
            )
            SELECT p.printer_id, p.model, s.site_name, p.location,
                   cm.meter AS current_meter,
                   cm.meter - COALESCE(lt.last_meter, cm.start_meter) AS pages_since_black_toner,
                   sup.rated_yield_pages AS black_toner_yield,
                   ROUND(100.0 * (cm.meter - COALESCE(lt.last_meter, cm.start_meter))
                         / sup.rated_yield_pages, 0) AS pct_of_yield_used
            FROM printers p
            JOIN sites s ON s.site_id = p.site_id
            JOIN current_meter cm ON cm.printer_id = p.printer_id
            LEFT JOIN last_toner lt ON lt.printer_id = p.printer_id
            JOIN supplies sup ON sup.compatible_model = p.model
                             AND sup.supply_type = 'Toner Cartridge' AND sup.color = 'Black'
            ORDER BY pct_of_yield_used DESC LIMIT 10;

