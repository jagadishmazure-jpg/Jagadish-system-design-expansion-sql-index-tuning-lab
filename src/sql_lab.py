import sqlite3

def make_db(n=2000):
    db=sqlite3.connect(":memory:"); db.row_factory=sqlite3.Row
    db.execute("CREATE TABLE accounts(id INTEGER PRIMARY KEY, email TEXT, balance INTEGER CHECK(balance>=0))")
    db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, account_id INTEGER, status TEXT, total INTEGER)")
    db.executemany("INSERT INTO accounts VALUES(?,?,?)",[(i,f"user{i}@example.test",1000) for i in range(1,n+1)])
    db.executemany("INSERT INTO orders VALUES(?,?,?,?)",[(i,(i% n)+1,"paid" if i%3 else "open",i%97) for i in range(1,n*2+1)])
    db.commit(); return db

def plan(db,sql,args=()):
    return " | ".join(str(r[-1]) for r in db.execute("EXPLAIN QUERY PLAN "+sql,args))

def transfer(db,src,dst,amount):
    if amount<=0: raise ValueError("amount must be positive")
    try:
        db.execute("BEGIN")
        cur=db.execute("UPDATE accounts SET balance=balance-? WHERE id=? AND balance>=?",(amount,src,amount))
        if cur.rowcount!=1: raise ValueError("insufficient funds or missing source")
        cur=db.execute("UPDATE accounts SET balance=balance+? WHERE id=?",(amount,dst))
        if cur.rowcount!=1: raise ValueError("missing destination")
        db.commit()
    except Exception:
        db.rollback(); raise

def add_indexes(db):
    db.execute("CREATE INDEX idx_accounts_email ON accounts(email)")
    db.execute("CREATE INDEX idx_orders_account_status ON orders(account_id,status)")
    db.commit()

def count_queries_for_orders(db,account_ids,batched=False):
    count=0
    if batched:
        marks=",".join("?"*len(account_ids)); count+=1
        rows=db.execute(f"SELECT account_id,COUNT(*) c FROM orders WHERE account_id IN ({marks}) GROUP BY account_id",account_ids).fetchall()
        return count,{r["account_id"]:r["c"] for r in rows}
    result={}
    for aid in account_ids:
        count+=1; result[aid]=db.execute("SELECT COUNT(*) c FROM orders WHERE account_id=?",(aid,)).fetchone()["c"]
    return count,result

def demo():
    db=make_db()
    print("before index:",plan(db,"SELECT id FROM accounts WHERE email=?",("user1500@example.test",)))
    add_indexes(db)
    print("after index:",plan(db,"SELECT id FROM accounts WHERE email=?",("user1500@example.test",)))
    print("composite left prefix:",plan(db,"SELECT id FROM orders WHERE account_id=? AND status=?",(7,"paid")))
    print("composite skipped left:",plan(db,"SELECT id FROM orders WHERE status=?",("paid",)))
    print("function wrapped:",plan(db,"SELECT id FROM accounts WHERE lower(email)=?",("user1500@example.test",)))
    transfer(db,1,2,125)
    print("balances after transfer:",[r[0] for r in db.execute("SELECT balance FROM accounts WHERE id IN (1,2) ORDER BY id")])
    try: transfer(db,1,2,999999)
    except ValueError as e: print("rejected transfer:",e)
    print("balances after rejected transfer:",[r[0] for r in db.execute("SELECT balance FROM accounts WHERE id IN (1,2) ORDER BY id")])
    print("N+1 queries:",count_queries_for_orders(db,[1,2,3,4,5])[0],"batched queries:",count_queries_for_orders(db,[1,2,3,4,5],True)[0])
if __name__=="__main__": demo()
