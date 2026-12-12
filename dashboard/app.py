from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

DB = Path(__file__).resolve().parents[1]/"data/olist.sqlite"
st.set_page_config(page_title="Olist historical analysis",layout="wide")
if not DB.exists():
    st.info("Run python src/build.py from the repository root to prepare the dataset.")
    st.stop()

@st.cache_data
def load(table, revision):
    columns = {
        "orders":"order_id, customer_state, month, value, freight, delay, duration, handling, transit, timing, review_score, seller",
        "items":"order_id, category, price",
        "payments":"order_id, payment_type",
        "customers":"state, first_state, first_timing, frequency, monetary, segment, full_window90",
    }
    with sqlite3.connect(DB) as conn:
        return pd.read_sql_query("SELECT "+columns[table]+" FROM "+table,conn)

def table(name):
    return load(name,DB.stat().st_mtime_ns)

o = table("orders")
state = st.sidebar.selectbox("Customer state",["All",*sorted(o.customer_state.dropna().unique())])
if state!="All":
    o = o[o.customer_state==state]
def chart(label,series):
    st.subheader(label)
    if series.empty:
        st.info("No eligible records for this selection.")
    else:
        st.bar_chart(series)

def business():
    st.title("Business performance")
    d = o[o.value.notna()]
    cols = st.columns(4)
    for col,(label,val) in zip(cols,[("Recorded orders",f"{len(o):,}"),("Item sales",f"R$ {d.value.sum():,.2f}"),("Freight",f"R$ {d.freight.sum():,.2f}"),("Average order",f"R$ {d.value.mean():,.2f}")]):
        col.metric(label,val)
    st.caption(f"{len(d):,} delivered orders with item prices. Sales exclude freight.")
    chart("Orders by purchase month",o.groupby("month").size())
    chart("Monthly item sales · BRL",d.groupby("month").value.sum())
    i = table("items")
    chart("Ten highest-selling categories · BRL",i[i.order_id.isin(d.order_id)].groupby("category").price.sum().nlargest(10))
    sold = i.merge(d[["order_id","month"]],on="order_id",validate="m:1")
    leaders = sold.groupby("category").price.sum().nlargest(4).index
    st.subheader("Monthly sales of leading categories · BRL")
    st.line_chart(sold[sold.category.isin(leaders)].pivot_table(index="month",columns="category",values="price",aggfunc="sum").fillna(0))
    pay = table("payments")
    chart("Payment records by method",pay[pay.order_id.isin(o.order_id)].payment_type.value_counts())

def retention():
    st.title("Customer retention")
    c = table("customers")
    cohort = c if state=="All" else c[c.first_state==state]
    if state!="All":
        c = c[c.state==state]
    st.metric("Unique customers",f"{len(c):,}")
    st.metric("Customers with multiple recorded orders",f"{c.frequency.gt(1).mean():.2%}")
    st.caption("Customer segments use the latest recorded state. The delivery cohort uses the first order’s state.")
    chart("Customers by order frequency",c.frequency.value_counts().sort_index())
    chart("Customers by historical RFM segment",c.segment.value_counts())
    chart("Delivered item sales by segment · BRL",c.groupby("segment").monetary.sum())
    chart("Customers by state",c.state.value_counts())
    st.subheader("Another purchase within 90 days of first delivery")
    st.caption("Complete follow-up through July 31, 2018. Repeat share ranges from zero to one.")
    eligible = cohort.dropna(subset=["full_window90"])
    if eligible.empty:
        st.info("No eligible customers for this selection.")
    else:
        st.dataframe(eligible.groupby(eligible.first_timing.eq("Late").map({True:"Late",False:"On time or early"})).full_window90.agg(customers="count",repeat_share="mean"))

def delivery():
    st.title("Delivery and satisfaction")
    d = o.dropna(subset=["delay"]).copy()
    d["late"] = d.delay.gt(0)
    st.caption(f"{len(d):,} delivered orders with usable dates. Delay uses calendar days.")
    st.metric("Late share",f"{d.late.mean():.2%}")
    st.dataframe(d[["delay","duration","handling","transit"]].agg(["count","mean","median"]))
    chart("Review score by delivery group · mean",d.groupby("timing").review_score.mean())
    for key in ["customer_state","seller"]:
        st.subheader("Delivery by "+key.replace("_"," "))
        st.dataframe(d.groupby(key).agg(orders=("late","size"),late_share=("late","mean"),median_delay_days=("delay","median")).sort_values("orders",ascending=False))
    st.caption("Seller comparisons include single-seller orders only.")

st.navigation([st.Page(business,title="Business performance"),st.Page(retention,title="Customer retention"),st.Page(delivery,title="Delivery and satisfaction")]).run()
