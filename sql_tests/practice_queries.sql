-- Practice queries. Run them with:  sqlite3 shop.db < schema.sql ; then paste each one.
-- Every query here is also asserted in test_data_quality.py.

-- 1. JOIN: every order with the customer's name
SELECT o.id, c.name, o.status, o.order_total
FROM orders o
JOIN customers c ON c.id = o.customer_id;

-- 2. LEFT JOIN + IS NULL: customers who never ordered
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;

-- 3. GROUP BY + HAVING: customers who spent over 3000 (excluding cancelled)
SELECT c.name, SUM(o.order_total) AS spent
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE o.status <> 'CANCELLED'
GROUP BY c.id
HAVING SUM(o.order_total) > 3000;

-- 4. Data check: orders whose header total != sum of their line items
SELECT o.id, o.order_total, SUM(oi.quantity * oi.unit_price) AS items_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id
HAVING ABS(o.order_total - SUM(oi.quantity * oi.unit_price)) > 0.01;

-- 5. Data check: line items sold at a price different from the catalogue
SELECT oi.id, p.name, oi.unit_price, p.price
FROM order_items oi
JOIN products p ON p.id = oi.product_id
WHERE oi.unit_price <> p.price;

-- 6. Window function: rank customers by total spend
SELECT c.name,
       SUM(o.order_total) AS spent,
       RANK() OVER (ORDER BY SUM(o.order_total) DESC) AS spend_rank
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE o.status <> 'CANCELLED'
GROUP BY c.id;

-- 7. Subquery: products that are out of stock but were ordered
SELECT name FROM products
WHERE stock = 0 AND id IN (SELECT product_id FROM order_items);
