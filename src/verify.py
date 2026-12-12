"""Verify source totals and dashboard rendering for full and filtered populations."""
from pathlib import Path
import sqlite3
import pandas as pd
from streamlit.testing.v1 import AppTest
from build import ROOT, DB
from dashboard_checks import check
from edge_checks import check_edges

check_edges()

with sqlite3.connect(DB) as conn:
    raw = ROOT/"data/raw"
    orders = pd.read_csv(raw/"olist_orders_dataset.csv")
    customers = pd.read_csv(raw/"olist_customers_dataset.csv")
    items = pd.read_csv(raw/"olist_order_items_dataset.csv")
    base = orders.merge(customers,on="customer_id",validate="m:1")
    for state in (None,"SP","AC"):
        selected = base if state is None else base[base.customer_state==state]
        sold = items[items.order_id.isin(selected.loc[selected.order_status=="delivered","order_id"])]
        where = "" if state is None else " where customer_state=?"
        count,value = conn.execute("select count(*),sum(value) from orders"+where,() if state is None else (state,)).fetchone()
        assert count==len(selected) and round(value,2)==round(sold.price.sum(),2)
    assert conn.execute("select count(*) from orders where timing='Late' and delay<=0 or timing='On estimate' and delay!=0").fetchone()[0]==0
    assert conn.execute("select count(*) from orders where sellers>1 and seller is not null").fetchone()[0]==0
    assert conn.execute("select count(*) from customers where repeat90=1 and frequency<2").fetchone()[0]==0

del raw,orders,customers,items,base,selected,sold
app = AppTest.from_file(str(ROOT/"dashboard/app.py"),default_timeout=90).run()
assert not app.exception
check(app,"business","All")
app.selectbox[0].select("AC").run()
check(app,"business","AC")
assert not app.exception
print("Source totals, cohort invariants and Streamlit business page passed.")
del app
for page in ("retention","delivery"):
    harness = f"""
import runpy
from unittest.mock import patch
with patch('streamlit.navigation'):
    namespace = runpy.run_path({str(ROOT/"dashboard/app.py")!r})
namespace[{page!r}]()
"""
    view = AppTest.from_string(harness,default_timeout=90).run()
    check(view,page,"All")
    assert not view.exception
    view.selectbox[0].select("AC").run()
    check(view,page,"AC")
    assert not view.exception
    del view
print("Retention and delivery views passed for full and state-filtered data.")
