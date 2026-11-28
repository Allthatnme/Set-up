-- Tickets by category
SELECT category, COUNT(*) AS tickets,
                   ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 1) AS pct
            FROM tickets GROUP BY category ORDER BY tickets DESC;

-- Average resolution time by priority
SELECT priority,
                   COUNT(*) AS resolved_tickets,
                   ROUND(AVG(julianday(closed_date) - julianday(opened_date)), 1) AS avg_days_to_close
            FROM tickets WHERE closed_date IS NOT NULL
            GROUP BY priority
            ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;

-- Technician workload and speed
SELECT t.full_name AS technician, t.team,
                   COUNT(*) AS tickets_handled,
                   SUM(CASE WHEN tk.closed_date IS NOT NULL THEN 1 ELSE 0 END) AS resolved,
                   ROUND(AVG(julianday(tk.closed_date) - julianday(tk.opened_date)), 1) AS avg_days_to_close
            FROM tickets tk JOIN technicians t ON t.technician_id = tk.technician_id
            GROUP BY t.technician_id ORDER BY tickets_handled DESC;

-- Monthly ticket volume
SELECT strftime('%Y-%m', opened_date) AS month, COUNT(*) AS tickets_opened
            FROM tickets GROUP BY month ORDER BY month;

-- Most troublesome assets
SELECT a.asset_type, a.make_model, a.location, COUNT(*) AS tickets
            FROM tickets tk JOIN assets a ON a.asset_id = tk.asset_id
            GROUP BY a.asset_id ORDER BY tickets DESC LIMIT 10;

-- Tickets by department
SELECT e.department, COUNT(*) AS tickets,
                   SUM(CASE WHEN tk.status IN ('Open','In Progress') THEN 1 ELSE 0 END) AS still_open
            FROM tickets tk JOIN employees e ON e.employee_id = tk.employee_id
            GROUP BY e.department ORDER BY tickets DESC;

-- Open backlog by priority
SELECT priority, COUNT(*) AS open_tickets,
                   ROUND(AVG(julianday('2025-11-27') - julianday(opened_date)), 0) AS avg_days_open
            FROM tickets WHERE status IN ('Open','In Progress')
            GROUP BY priority
            ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;

