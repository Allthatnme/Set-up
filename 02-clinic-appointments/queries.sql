-- No-show rate by provider
SELECT p.full_name AS provider, p.specialty,
                   COUNT(*) AS total_appts,
                   SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
                   ROUND(100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS no_show_pct
            FROM appointments a JOIN providers p ON p.provider_id = a.provider_id
            WHERE a.status != 'Scheduled'
            GROUP BY p.provider_id ORDER BY no_show_pct DESC;

-- Appointments by visit type
SELECT visit_type, COUNT(*) AS appointments,
                   ROUND(AVG(duration_min), 1) AS avg_duration_min
            FROM appointments GROUP BY visit_type ORDER BY appointments DESC;

-- Busiest days of the week
SELECT CASE CAST(strftime('%w', appt_date) AS INTEGER)
                       WHEN 0 THEN 'Sunday' WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'
                       WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday' WHEN 5 THEN 'Friday'
                       ELSE 'Saturday' END AS day_of_week,
                   COUNT(*) AS appointments
            FROM appointments GROUP BY day_of_week ORDER BY appointments DESC;

-- Monthly appointment volume
SELECT strftime('%Y-%m', appt_date) AS month,
                   COUNT(*) AS appointments,
                   SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed,
                   SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows
            FROM appointments GROUP BY month ORDER BY month;

-- Patients with most visits
SELECT pt.patient_id, pt.first_name || ' ' || pt.last_name AS patient,
                   pt.insurance, COUNT(*) AS visits
            FROM appointments a JOIN patients pt ON pt.patient_id = a.patient_id
            WHERE a.status = 'Completed'
            GROUP BY pt.patient_id ORDER BY visits DESC LIMIT 10;

-- No-show rate by insurance
SELECT pt.insurance,
                   COUNT(*) AS total_appts,
                   ROUND(100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS no_show_pct
            FROM appointments a JOIN patients pt ON pt.patient_id = a.patient_id
            WHERE a.status != 'Scheduled'
            GROUP BY pt.insurance ORDER BY no_show_pct DESC;

-- Provider workload by clinic
SELECT p.clinic, p.specialty, COUNT(*) AS appointments,
                   ROUND(SUM(a.duration_min) / 60.0, 1) AS scheduled_hours
            FROM appointments a JOIN providers p ON p.provider_id = a.provider_id
            GROUP BY p.clinic, p.specialty ORDER BY appointments DESC;

