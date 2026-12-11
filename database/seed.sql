
-- =================================
-- INSERT CUSTOMERS
-- =================================

INSERT INTO customers (full_name, email)
VALUES
('John Moyo', 'john@example.com'),
('Mary Dube', 'mary@example.com'),
('Peter Ndlovu', 'peter@example.com');


-- =================================
-- INSERT RECIPIENTS
-- =================================

INSERT INTO recipients
(customer_id, full_name, phone)
VALUES
(1, 'Tinashe Moyo', '+263771111111'),
(1, 'Sarah Moyo', '+263772222222'),
(2, 'Blessing Dube', '+263773333333'),
(3, 'David Ndlovu', '+263774444444');


-- =================================
-- INSERT TRANSFERS
-- Amounts are stored in cents
-- =================================

INSERT INTO transfers
(customer_id, recipient_id, amount_cents,
 fee_cents, total_cents, status, created_at)
VALUES

(1, 1, 10000, 200, 10200, 'PENDING',
 '2026-12-08 08:00:00'),

(1, 2, 5000, 200, 5200, 'PAID',
 '2026-12-08 09:00:00'),

(2, 3, 10000, 300, 10300, 'PAID',
 '2026-12-08 10:00:00'),

(3, 4, 20000, 600, 20600, 'FAILED',
 '2026-12-08 11:00:00'),

(1, 1, 50000, 1500, 51500, 'PENDING',
 '2026-12-07 12:00:00'),

(2, 3, 30000, 900, 30900, 'CANCELLED',
 '2026-12-07 13:00:00'),

(3, 4, 100000, 3000, 103000, 'PAID',
 '2026-12-07 14:00:00'),

(1, 2, 15000, 450, 15450, 'PAID',
 '2026-11-20 15:00:00'),

(2, 3, 25000, 750, 25750, 'PENDING',
 '2026-11-15 16:00:00'),

(3, 4, 40000, 1200, 41200, 'FAILED',
 '2026-11-10 17:00:00');
