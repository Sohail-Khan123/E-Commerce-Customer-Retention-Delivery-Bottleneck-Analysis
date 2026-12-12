from pathlib import Path
import sqlite3
import pandas as pd
from build import DB, ROOT, REPORT

def profile():
    with sqlite3.connect(DB) as conn:
        statuses = pd.read_sql((ROOT/"sql/quality.sql").read_text(),conn)
        statuses.to_csv(REPORT/"quality_by_status.csv",index=False)
        o = pd.read_sql("select * from orders",conn)
        i = pd.read_sql("select price,freight_value from items",conn)
        commercial = i.describe(percentiles=[.01,.5,.95,.99]).T
        operational = o[["handling","transit","duration","delay"]].describe(percentiles=[.01,.5,.95,.99]).T
        pd.concat([commercial,operational]).to_csv(REPORT/"outlier_profile.csv")
        quality = {}
        for table in ("items","payments"):
            quality[table+" without order"] = conn.execute(f"select count(*) from {table} t left join orders o using(order_id) where o.order_id is null").fetchone()[0]
        quality["orders without customer identity"] = int(o.customer_unique_id.isna().sum())
        for label,start,end in [("handling","order_purchase_timestamp","order_delivered_carrier_date"),("transit","order_delivered_carrier_date","order_delivered_customer_date"),("duration","order_purchase_timestamp","order_delivered_customer_date")]:
            quality["negative "+label] = int((pd.to_datetime(o[end])<pd.to_datetime(o[start])).sum())
        quality["orders with several sellers"] = int(o.sellers.gt(1).sum())
        pd.Series(quality,name="rows").rename_axis("check").to_csv(REPORT/"quality_checks.csv")

if __name__=="__main__":
    profile()
