"""Build the historical Olist analytical database from the original nine CSVs."""
from pathlib import Path
import sqlite3
import tempfile
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/olist.sqlite"
REPORT = ROOT / "reports"

def build():
    tables = {}
    profile = []
    keys = dict(orders=["order_id"], customers=["customer_id"], sellers=["seller_id"],
                products=["product_id"], order_items=["order_id","order_item_id"],
                order_payments=["order_id","payment_sequential"],
                order_reviews=["order_id","review_id"], product_category_name_translation=["product_category_name"])
    for path in sorted((ROOT/"data/raw").glob("*.csv")):
        name = path.stem.removeprefix("olist_").removesuffix("_dataset")
        frame = pd.read_csv(path, dtype={c:"string" for c in pd.read_csv(path,nrows=0) if "zip_code_prefix" in c})
        for col in frame:
            if col.endswith(("_timestamp","_date")):
                frame[col] = pd.to_datetime(frame[col],errors="coerce")
            profile.append((name,col,str(frame[col].dtype),len(frame),frame[col].isna().sum(),
                            ",".join(keys.get(name,[])),frame.duplicated(keys.get(name)).sum()))
        tables[name] = frame
    if set(tables) != set(keys)|{"geolocation"}:
        raise ValueError("Expected the nine original Olist CSVs in data/raw")
    REPORT.mkdir(exist_ok=True)
    pd.DataFrame(profile,columns=["table","column","dtype","rows","missing","candidate_key","duplicate_key_rows"]).to_csv(REPORT/"inventory.csv",index=False)
    items = tables["order_items"].merge(tables["products"][["product_id","product_category_name"]],how="left",validate="m:1").merge(tables["product_category_name_translation"],how="left",validate="m:1")
    items["category"] = items.product_category_name_english.fillna(items.product_category_name).fillna("Unknown")
    agg = items.groupby("order_id").agg(sales=("price","sum"),freight=("freight_value","sum"),sellers=("seller_id","nunique"),seller=("seller_id","first"))
    agg.loc[agg.sellers.ne(1),"seller"] = None
    payments = tables["order_payments"]
    reviews = tables["order_reviews"].query("1 <= review_score <= 5").dropna(subset=["review_answer_timestamp"]).sort_values(["review_answer_timestamp","review_id","review_score"]).drop_duplicates("order_id",keep="last")
    o = tables["orders"].merge(tables["customers"],on="customer_id",how="left",validate="m:1").merge(agg,on="order_id",how="left",validate="1:1").merge(reviews[["order_id","review_score"]],how="left",on="order_id",validate="1:1")
    o = o.join(payments.groupby("order_id").payment_value.sum(),on="order_id")
    assert o.order_id.is_unique and len(o)==len(tables["orders"])
    for total,raw in [(o.sales,items.price),(o.freight,items.freight_value),(o.payment_value,payments.payment_value)]:
        assert round(total.sum(),2)==round(raw.sum(),2)
    p,a,h,e = (o[c] for c in ["order_purchase_timestamp","order_delivered_customer_date","order_delivered_carrier_date","order_estimated_delivery_date"])
    delivered = o.order_status.eq("delivered")
    o["delay"] = (a.dt.normalize()-e.dt.normalize()).dt.days.where(delivered & a.ge(p))
    o["timing"] = o.delay.map(lambda d: None if pd.isna(d) else "Late" if d>0 else "Early" if d<0 else "On estimate")
    for label,delta in [("duration",a-p),("handling",h-p),("transit",a-h)]:
        days = delta.dt.total_seconds()/86400
        o[label] = days.where(delivered & days.ge(0))
    o["month"] = p.dt.strftime("%Y-%m")
    o["value"] = o.sales.where(delivered)
    o = o.sort_values(["order_purchase_timestamp","order_id"])
    uid = "customer_unique_id"
    first = o.drop_duplicates(uid).set_index(uid)
    c = o.groupby(uid).agg(frequency=("order_id","nunique"),monetary=("value","sum"),last=("order_purchase_timestamp","max"),state=("customer_state","last"))
    c["recency"] = (p.max().normalize()-c["last"].dt.normalize()).dt.days
    for field in ["recency","frequency","monetary"]:
        rank = c[field].rank(method="average",pct=True,ascending=field!="recency")
        c[field+"_score"] = np.ceil(5*rank).clip(1,5).astype(int)
    c["segment"] = np.select([(c.recency_score>=4)&(c.monetary_score>=4),c.recency_score<=2,c.frequency_score>=4],["Active high value","Historically inactive","Returning"],default="Occasional")
    c["first_timing"] = first.timing
    c["first_state"] = first.customer_state
    for window in (60,90):
        end = first.order_delivered_customer_date + pd.Timedelta(days=window)
        eligible = first.timing.notna() & end.le(p.max())
        follow = o.join(first.order_delivered_customer_date.rename("start"),on=uid).join(end.rename("end"),on=uid)
        repeated = follow.order_purchase_timestamp.gt(follow.start)&follow.order_purchase_timestamp.le(follow.end)
        c[f"repeat{window}"] = repeated.groupby(follow[uid]).any().astype(float).where(eligible)
        # Orders taper sharply during late August; July is the last full month before that taper.
        c[f"full_window{window}"] = c[f"repeat{window}"].where(end.lt(pd.Timestamp("2018-08-01")))
    with tempfile.TemporaryDirectory(dir=DB.parent) as tmp:
        staged = Path(tmp)/DB.name
        conn = sqlite3.connect(staged)
        try:
            for name,frame in dict(orders=o,customers=c.reset_index(),items=items,payments=payments,sellers=tables["sellers"]).items():
                frame.to_sql(name,conn,index=False)
        finally:
            conn.close()
        staged.replace(DB)
    print(f"Built {DB} with {len(o):,} orders")
if __name__ == "__main__":
    build()
