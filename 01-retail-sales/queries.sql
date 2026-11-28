-- Monthly revenue trend
SELECT strftime('%Y-%m', o.order_date) AS month,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
            FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY month ORDER BY month;

-- Top 10 customers by spend
SELECT c.customer_id, c.first_name || ' ' || c.last_name AS customer,
                   c.city, c.state,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spent
            FROM customers c
            JOIN orders o ON o.customer_id = c.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY c.customer_id ORDER BY total_spent DESC LIMIT 10;

-- Revenue and margin by category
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
            GROUP BY p.category ORDER BY revenue DESC;

-- Best-selling products
SELECT p.product_name, p.category,
                   SUM(oi.quantity) AS units_sold,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            JOIN orders o ON o.order_id = oi.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY p.product_id ORDER BY units_sold DESC LIMIT 10;

-- Order status breakdown
SELECT status, COUNT(*) AS orders,
                   ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS pct_of_orders
            FROM orders GROUP BY status ORDER BY orders DESC;

-- Repeat vs one-time customers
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
            GROUP BY customer_type;

-- Average order value by state
SELECT c.state,
                   COUNT(DISTINCT o.order_id) AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
            FROM customers c
            JOIN orders o ON o.customer_id = c.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status IN ('completed','shipped')
            GROUP BY c.state ORDER BY avg_order_value DESC;

