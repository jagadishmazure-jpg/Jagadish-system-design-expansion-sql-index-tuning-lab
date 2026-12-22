import pytest
from sql_lab import *
def test_index_changes_plan():
    db=make_db(200); assert "SCAN" in plan(db,"SELECT id FROM accounts WHERE email=?",("user9@example.test",))
    add_indexes(db); assert "SEARCH" in plan(db,"SELECT id FROM accounts WHERE email=?",("user9@example.test",))
def test_composite_left_prefix():
    db=make_db(200); add_indexes(db)
    assert "idx_orders_account_status" in plan(db,"SELECT id FROM orders WHERE account_id=? AND status=?",(1,"paid"))
def test_transfer_atomic_success():
    db=make_db(10); transfer(db,1,2,40)
    assert [r[0] for r in db.execute("SELECT balance FROM accounts WHERE id IN(1,2) ORDER BY id")]==[960,1040]
def test_transfer_rolls_back():
    db=make_db(10)
    with pytest.raises(ValueError): transfer(db,1,999,40)
    assert db.execute("SELECT balance FROM accounts WHERE id=1").fetchone()[0]==1000
def test_check_constraint_and_insufficient():
    db=make_db(10)
    with pytest.raises(ValueError): transfer(db,1,2,5000)
def test_batched_avoids_n_plus_one():
    db=make_db(50); assert count_queries_for_orders(db,[1,2,3])[0]==3
    assert count_queries_for_orders(db,[1,2,3],True)[0]==1
def test_negative_amount_rejected():
    db=make_db(10)
    with pytest.raises(ValueError): transfer(db,1,2,-5)
