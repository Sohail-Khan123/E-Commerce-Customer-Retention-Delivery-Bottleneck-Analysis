"""Check actual source edge cases against independently derived expectations."""
import sqlite3
import pandas as pd
import numpy as np
from build import DB, ROOT

def check_edges():
    raw = ROOT/'data/raw'
    with sqlite3.connect(DB) as db:
        o = pd.read_sql('select * from orders',db).set_index('order_id')
        c = pd.read_sql('select * from customers',db).set_index('customer_unique_id')
    for field,filename,column in [('payment_value','order_payments','payment_value'),('sales','order_items','price')]:
        rows = pd.read_csv(raw/f'olist_{filename}_dataset.csv')
        counts = rows.order_id.value_counts()
        multiple = counts[counts>1].index
        assert len(multiple)>0
        np.testing.assert_allclose(o.loc[multiple,field],rows.groupby('order_id')[column].sum().loc[multiple])
    reviews = pd.read_csv(raw/'olist_order_reviews_dataset.csv').dropna(subset=['review_answer_timestamp'])
    latest = reviews.sort_values(['order_id','review_answer_timestamp','review_id','review_score']).groupby('order_id').tail(1).set_index('order_id')
    both = latest.index.intersection(o.index)
    np.testing.assert_array_equal(o.loc[both,'review_score'],latest.loc[both,'review_score'])
    valid = o.order_status.eq('delivered')
    actual = pd.to_datetime(o.order_delivered_customer_date)
    promise = pd.to_datetime(o.order_estimated_delivery_date)
    expected = (actual.dt.normalize()-promise.dt.normalize()).dt.days.where(valid & actual.ge(pd.to_datetime(o.order_purchase_timestamp)))
    np.testing.assert_allclose(o.delay,expected,equal_nan=True)
    assert expected.eq(0).any() and expected.isna().any()
    assert c.groupby('frequency').frequency_score.nunique().max()==1
    first = o.reset_index().sort_values(['order_purchase_timestamp','order_id']).drop_duplicates('customer_unique_id').set_index('customer_unique_id')
    for days in (60,90):
        start = pd.to_datetime(first.order_delivered_customer_date)
        end = start + pd.Timedelta(days=days)
        eligible = first.delay.notna() & end.lt('2018-08-01')
        purchases = pd.to_datetime(o.order_purchase_timestamp)
        later = purchases.gt(o.customer_unique_id.map(start)) & purchases.le(o.customer_unique_id.map(end))
        repeat = later.groupby(o.customer_unique_id).max().astype(float).where(eligible)
        np.testing.assert_allclose(c[f'full_window{days}'],repeat.reindex(c.index),equal_nan=True)
