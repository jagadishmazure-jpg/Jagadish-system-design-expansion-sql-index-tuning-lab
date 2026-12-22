# SQL Databases, Indexes and Tuning Lab

By Aventure Cloud

Offline SQLite lab: ACID transfer, B-tree index plans, composite left-prefix rule, N+1 detection, and function-wrapped columns.

## Run (offline, standard library only)

```bash
python3 src/demo.py
python3 eval_gate.py
~/.local/bin/uv run --with pytest python -m pytest -q
```

## Real output

Demo (`python3 src/demo.py`):

```text
before index: SCAN accounts
after index: SEARCH accounts USING COVERING INDEX idx_accounts_email (email=?)
composite left prefix: SEARCH orders USING COVERING INDEX idx_orders_account_status (account_id=? AND status=?)
composite skipped left: SCAN orders USING COVERING INDEX idx_orders_account_status
function wrapped: SCAN accounts USING COVERING INDEX idx_accounts_email
balances after transfer: [875, 1125]
rejected transfer: insufficient funds or missing source
balances after rejected transfer: [875, 1125]
N+1 queries: 5 batched queries: 1
```

Evaluation gate (`python3 eval_gate.py`):

```text
rejected bypass: (1, 2, 99999)
rejected bypass: (1, 2, -10)
rejected bypass: (1, 999, 10)
EVAL GATE PASS: atomicity and balance guardrails reject bypass attempts
```

## Honest limits

ACID, WAL idea, isolation levels, MVCC, B-tree vs LSM, composite indexes, EXPLAIN, N+1, sargable predicates. SQLite plans illustrate ideas; production engines differ in planner details. This lab is a teaching model, not a production system. No cloud resources were created and nothing was deployed.

## Licence

MIT. See LICENSE.
