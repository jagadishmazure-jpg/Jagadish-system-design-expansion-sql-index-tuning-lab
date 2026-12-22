import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'src'))
from sql_lab import *
db=make_db(50)
# bypass attempts: overdraw, negative amount, missing destination must all be rejected with no partial change
for args in [(1,2,99999),(1,2,-10),(1,999,10)]:
    try:
        transfer(db,*args); print("FAIL bypass accepted",args); raise SystemExit(1)
    except ValueError:
        print("rejected bypass:",args)
assert db.execute("SELECT balance FROM accounts WHERE id=1").fetchone()[0]==1000
print("EVAL GATE PASS: atomicity and balance guardrails reject bypass attempts")
