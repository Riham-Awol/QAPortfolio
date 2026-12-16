-- PaySim SQL validation checks (SQLite). Fictional data produced by the automated test runs.
-- Each check starts with a "-- name:" line and a "-- expect:" line that says what a healthy database returns.

-- name: Q01 SELECT: latest five payments of merchant MER-A
-- expect: rows (any)
SELECT id, reference, amount_cents / 100.0 AS amount, currency, status, created_at
FROM transactions WHERE merchant_id = 'MER-A' ORDER BY created_at DESC LIMIT 5;

-- name: Q02 Filtering and sorting: declined payments by amount
-- expect: rows (any)
SELECT id, merchant_id, account_id, amount_cents / 100.0 AS amount, decline_reason
FROM transactions WHERE status = 'DECLINED' ORDER BY amount_cents DESC, id;

-- name: Q03 JOIN: payments with merchant and payer names
-- expect: rows (any)
SELECT t.id, m.name AS merchant, a.holder AS payer, t.amount_cents / 100.0 AS amount, t.status
FROM transactions t JOIN merchants m ON m.id = t.merchant_id JOIN accounts a ON a.id = t.account_id
ORDER BY t.id LIMIT 8;

-- name: Q04 GROUP BY: status summary per merchant
-- expect: rows (any)
SELECT merchant_id, status, COUNT(*) AS payments, SUM(amount_cents) / 100.0 AS total
FROM transactions GROUP BY merchant_id, status ORDER BY merchant_id, status;

-- name: Q05 Duplicate detection: one Idempotency-Key, more than one completed payment
-- expect: no rows
SELECT merchant_id, idempotency_key, COUNT(*) AS payments, GROUP_CONCAT(id) AS transaction_ids
FROM transactions WHERE status <> 'TIMEOUT'
GROUP BY merchant_id, idempotency_key HAVING COUNT(*) > 1;

-- name: Q06 NULL validation: required fields and reversal timestamps
-- expect: no rows
SELECT id, status, reversed_at FROM transactions
WHERE merchant_id IS NULL OR account_id IS NULL OR amount_cents IS NULL OR reference IS NULL OR created_at IS NULL
   OR (status = 'REVERSED' AND reversed_at IS NULL)
   OR (status <> 'REVERSED' AND reversed_at IS NOT NULL)
   OR (status = 'DECLINED' AND decline_reason IS NULL);

-- name: Q07 Record count validation: ledger entries per transaction status
-- expect: no rows
SELECT t.id, t.status,
       SUM(l.entry_type = 'DEBIT') AS debits, SUM(l.entry_type = 'CREDIT') AS credits
FROM transactions t LEFT JOIN ledger l ON l.txn_id = t.id
GROUP BY t.id
HAVING NOT (
     (t.status = 'APPROVED' AND COALESCE(SUM(l.entry_type = 'DEBIT'), 0) = 1 AND COALESCE(SUM(l.entry_type = 'CREDIT'), 0) = 0)
  OR (t.status = 'REVERSED' AND COALESCE(SUM(l.entry_type = 'DEBIT'), 0) = 1 AND COALESCE(SUM(l.entry_type = 'CREDIT'), 0) = 1)
  OR (t.status IN ('DECLINED', 'TIMEOUT') AND COUNT(l.id) = 0));

-- name: Q08 Data consistency: opening balance - debits + credits = current balance
-- expect: no rows
WITH opening(id, cents) AS (VALUES ('ACC-1001', 10000000), ('ACC-1002', 5000), ('ACC-1003', 1000000), ('ACC-1004', 10000000), ('ACC-1005', 10000000)),
moves AS (SELECT account_id, SUM(CASE entry_type WHEN 'DEBIT' THEN -amount_cents ELSE amount_cents END) AS net FROM ledger GROUP BY account_id)
SELECT a.id, o.cents / 100.0 AS opening, COALESCE(m.net, 0) / 100.0 AS ledger_net, a.balance_cents / 100.0 AS balance
FROM accounts a JOIN opening o ON o.id = a.id LEFT JOIN moves m ON m.account_id = a.id
WHERE o.cents + COALESCE(m.net, 0) <> a.balance_cents;

-- name: Q09 Data consistency: money moved for timed-out payments
-- expect: no rows
SELECT t.id, t.reference, l.entry_type, l.amount_cents / 100.0 AS amount
FROM transactions t JOIN ledger l ON l.txn_id = t.id WHERE t.status = 'TIMEOUT';

-- name: Q10 Transaction verification: full trail of every retried (SLOW-) payment
-- expect: rows (one TIMEOUT without ledger entry, then one APPROVED with one DEBIT, per reference)
SELECT t.reference, t.id, t.status, l.entry_type, l.amount_cents / 100.0 AS amount
FROM transactions t LEFT JOIN ledger l ON l.txn_id = t.id
WHERE t.reference LIKE 'SLOW-%' ORDER BY t.reference, t.id, l.id;

-- name: Q11 Reconciliation per merchant (net = approved - reversed)
-- expect: rows (any)
SELECT merchant_id,
       SUM(status IN ('APPROVED', 'REVERSED')) AS approved_count,
       SUM(CASE WHEN status IN ('APPROVED', 'REVERSED') THEN amount_cents ELSE 0 END) / 100.0 AS gross,
       SUM(CASE WHEN status = 'REVERSED' THEN amount_cents ELSE 0 END) / 100.0 AS reversed,
       SUM(CASE WHEN status = 'APPROVED' THEN amount_cents ELSE 0 END) / 100.0 AS net
FROM transactions GROUP BY merchant_id ORDER BY merchant_id;

-- name: Q12 Orphans and limits: ledger rows without a payment, amounts outside 1.00-50,000.00
-- expect: no rows
SELECT 'orphan ledger row' AS problem, l.txn_id AS id FROM ledger l LEFT JOIN transactions t ON t.id = l.txn_id WHERE t.id IS NULL
UNION ALL
SELECT 'amount out of range', id FROM transactions WHERE amount_cents < 100 OR amount_cents > 5000000;

-- name: Q13 Transaction verification: a reversal is atomic (status, timestamp and credit together)
-- expect: no rows
SELECT t.id FROM transactions t
WHERE t.status = 'REVERSED'
  AND NOT EXISTS (SELECT 1 FROM ledger l WHERE l.txn_id = t.id AND l.entry_type = 'CREDIT' AND l.amount_cents = t.amount_cents);
