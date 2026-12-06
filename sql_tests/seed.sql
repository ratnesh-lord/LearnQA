INSERT INTO customers VALUES
 (1, 'Asha Rao',     'asha@example.com',   'Bengaluru', '2026-01-05'),
 (2, 'Vikram Shah',  'vikram@example.com', 'Mumbai',    '2026-02-11'),
 (3, 'Meera Iyer',   'meera@example.com',  'Chennai',   '2026-03-20'),
 (4, 'Rahul Verma',  'rahul@example.com',  'Delhi',     '2026-04-02');

INSERT INTO products VALUES
 (1, 'Wireless Mouse', 799.0,  50),
 (2, 'USB-C Hub',      1499.0, 20),
 (3, 'Laptop Stand',   1199.0, 0),
 (4, 'Keyboard',       2499.0, 15);

INSERT INTO orders VALUES
 (1, 1, 'DELIVERED', 2297.0, '2026-05-01'),
 (2, 1, 'SHIPPED',   2499.0, '2026-05-14'),
 (3, 2, 'PLACED',    1499.0, '2026-05-20'),
 (4, 3, 'CANCELLED', 799.0,  '2026-05-22'),
 (5, 2, 'DELIVERED', 3298.0, '2026-06-01');

INSERT INTO order_items VALUES
 (1, 1, 1, 1, 799.0),
 (2, 1, 2, 1, 1498.0),
 (3, 2, 4, 1, 2499.0),
 (4, 3, 2, 1, 1499.0),
 (5, 4, 1, 1, 799.0),
 (6, 5, 1, 1, 799.0),
 (7, 5, 4, 1, 2499.0);
