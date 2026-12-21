USE customer_sales_db;

INSERT INTO customers VALUES
(1, 'Amit Sharma', 'amit@example.com', 'Kolkata', 'West Bengal', '700001', '2024-01-10'),
(2, 'Priya Das', 'priya@example.com', 'Delhi', 'Delhi', '110001', '2024-02-12'),
(3, 'Rahul Sen', 'rahul@example.com', 'Mumbai', 'Maharashtra', '400001', '2024-03-05'),
(4, 'Neha Roy', 'neha@example.com', 'Bengaluru', 'Karnataka', '560001', '2024-04-18'),
(5, 'Arjun Mehta', 'arjun@example.com', 'Pune', 'Maharashtra', '411001', '2024-05-22')
ON DUPLICATE KEY UPDATE customer_name=VALUES(customer_name);

INSERT INTO products VALUES
(101, 'Laptop', 'Electronics', 55000.00, 20),
(102, 'Mouse', 'Accessories', 650.00, 100),
(103, 'Keyboard', 'Accessories', 1200.00, 75),
(104, 'Office Chair', 'Furniture', 8500.00, 15),
(105, 'Monitor', 'Electronics', 12500.00, 30)
ON DUPLICATE KEY UPDATE product_name=VALUES(product_name);

INSERT INTO orders VALUES
(1001, 1, '2025-01-05', 'completed', 'UPI'),
(1002, 2, '2025-01-12', 'completed', 'Card'),
(1003, 1, '2025-02-03', 'completed', 'UPI'),
(1004, 3, '2025-02-18', 'cancelled', 'Card'),
(1005, 4, '2025-03-09', 'completed', 'Cash'),
(1006, 5, '2025-03-21', 'completed', 'UPI'),
(1007, 2, '2025-04-02', 'completed', 'Card')
ON DUPLICATE KEY UPDATE order_status=VALUES(order_status);

INSERT INTO order_items VALUES
(1, 1001, 101, 1, 55000.00),
(2, 1001, 102, 2, 650.00),
(3, 1002, 104, 1, 8500.00),
(4, 1003, 103, 2, 1200.00),
(5, 1003, 105, 1, 12500.00),
(6, 1004, 102, 1, 650.00),
(7, 1005, 104, 1, 8500.00),
(8, 1006, 101, 1, 55000.00),
(9, 1006, 103, 1, 1200.00),
(10, 1007, 105, 2, 12500.00)
ON DUPLICATE KEY UPDATE quantity=VALUES(quantity);
