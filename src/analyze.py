"""Regenerate figures, statistics, report, printable slide deck and analysis notebooks."""
import json
import sqlite3
from html import escape
from statistics import NormalDist
import pandas as pd
import numpy as np
import nbformat as nb
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build import ROOT, DB, REPORT
from quality import profile

profile()

conn = sqlite3.connect(DB)
def query(sql):
    return pd.read_sql(sql,conn)
o = query("select * from orders order by order_purchase_timestamp, order_id")
c = query("select * from customers")
d = o.dropna(subset=["delay"]).copy()
d["late"] = d.delay.gt(0)
r = d.dropna(subset=["review_score"]).drop_duplicates("customer_unique_id")
late,early = [r.loc[r.late.eq(flag),"review_score"] for flag in (True,False)]
u,p = stats.mannwhitneyu(late,early)
groups = [v.review_score for _,v in r.groupby("timing")]
h,ph = stats.kruskal(*groups)
rho,ps = stats.spearmanr(r.delay,r.review_score)
results = [
    ["Mann–Whitney U",len(r),u,p,"rank-biserial",2*u/(len(late)*len(early))-1],
    ["Kruskal–Wallis",len(r),h,ph,"epsilon squared",(h-len(groups)+1)/(len(r)-len(groups))],
    ["Spearman",len(r),rho,ps,"rho",rho]]
cohorts = []
def wilson(k,n):
    z = NormalDist().inv_cdf(.975)
    center = (k/n+z*z/(2*n))/(1+z*z/n)
    half = z*np.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))/(1+z*z/n)
    return center-half,center+half
for cutoff,window in [(cutoff,w) for cutoff in ("July 31","October 17") for w in (90,60)]:
    col = f"full_window{window}" if cutoff=="July 31" else f"repeat{window}"
    eligible = c.dropna(subset=[col])
    tab = pd.crosstab(eligible.first_timing.eq("Late"),eligible[col]).reindex(index=[False,True],columns=[0,1],fill_value=0)
    chi,pchi,_,expected = stats.chi2_contingency(tab,correction=False)
    test,stat,prob = ("chi-square",chi,pchi) if expected.min()>=5 else ("Fisher exact",*stats.fisher_exact(tab))
    n = tab.sum(axis=1)
    rate = tab[1]/n
    diff = rate.iloc[1]-rate.iloc[0]
    lo,hi = zip(*(wilson(k,total) for k,total in zip(tab[1],n)))
    low = diff-np.hypot(rate.iloc[1]-lo[1],hi[0]-rate.iloc[0])
    high = diff+np.hypot(hi[1]-rate.iloc[1],rate.iloc[0]-lo[0])
    results.append([f"{window}-day {test} through {cutoff}",len(eligible),stat,prob,"risk difference",diff])
    cohorts.append(f"{window} days through {cutoff} | {n.iloc[1]:,} | {rate.iloc[1]:.2%} | {n.iloc[0]:,} | {rate.iloc[0]:.2%} | {100*diff:+.2f} pp ({100*low:+.2f} to {100*high:+.2f}) | {len(c)-len(eligible):,}")
tests = pd.DataFrame(results,columns=["test","n","statistic","p","effect","estimate"])
tests.to_csv(REPORT/"tests.csv",index=False)
monthly = o.groupby("month").agg(orders=("order_id","size"),sales=("value","sum"))
category = query("select category,sum(price) sales from items join orders using(order_id) where value is not null group by category order by sales desc")
regional = d.groupby("customer_state").late.agg(["size","mean"]).sort_values("size",ascending=False)
fig,axes = plt.subplots(2,2,figsize=(12,8),layout="constrained")
monthly.sales.plot(ax=axes[0,0],title="Delivered item sales by purchase month",ylabel="BRL")
category.head(6).set_index("category").sales.sort_values().plot.barh(ax=axes[0,1],title="Leading categories by delivered sales",xlabel="BRL")
regional.head(8)["mean"].mul(100).plot.bar(ax=axes[1,0],title="Late deliveries in eight busiest states",ylabel="% of eligible deliveries",rot=0)
r.groupby("timing").review_score.mean().plot.bar(ax=axes[1,1],title="Mean score by delivery timing",ylabel="Review score (1–5)",rot=0)
fig.savefig(REPORT/"findings.png",dpi=150)
plt.close(fig)
segments = c.groupby("segment").monetary.agg(["size","sum"]).sort_values("sum",ascending=False)
segments.to_csv(REPORT/"segments.csv")
regional.to_csv(REPORT/"states.csv")
def money(x): return f"R$ {x:,.2f}"
sections = [
("Business performance",f"The dataset contains {len(o):,} orders. Delivered item sales total {money(o.value.sum())}, averaging {money(o.value.mean())} across {o.value.count():,} priced delivered orders. Sales peaked in {monthly.sales.idxmax()} at {money(monthly.sales.max())}. The leading category was {category.category.iloc[0]} at {money(category.sales.iloc[0])}. Partial months at the edges of the dataset affect trend comparisons."),
("Delivery bottlenecks",f"{d.late.sum():,} of {len(d):,} eligible deliveries arrived late ({d.late.mean():.2%}). Among the eight busiest states, {regional.head(8)['mean'].idxmax()} had the largest late share ({regional.head(8)['mean'].max():.2%}). Median purchase-to-carrier time was {d.handling.median():.1f} days and median carrier transit was {d.transit.median():.1f} days. Review carrier routes and promised dates in high-volume states with elevated late shares. Stage duration alone cannot identify who caused a missed promise."),
("Reviews and delivery",f"On the earliest eligible reviewed order per customer, mean review score was {late.mean():.2f} for {len(late):,} late orders and {early.mean():.2f} for {len(early):,} on-time or early orders. The Mann–Whitney rank-biserial effect was {results[0][-1]:.3f}. Delay and review score had Spearman correlation {rho:.3f}. Product, region and seller differences may contribute to these associations."),
("Customer value",f"{len(c):,} unique customers placed orders and {c.frequency.gt(1).mean():.2%} placed more than one. At the historical reference date {o.order_purchase_timestamp.max()[:10]}, the active high-value segment included {segments.loc['Active high value','size']:,} customers and accounted for {money(segments.loc['Active high value','sum'])} in delivered item sales. Frequency counts every distinct recorded order, including later cancellations."),
("Purchases after delivery","The table compares another recorded purchase after a customer's first delivery. A customer must have a classifiable first order and the full follow-up window. Differences are late minus on-time or early, with 95% Newcombe intervals. Rare repeats and the end of observation limit interpretation."),
("Methods and limitations","The analysis uses the historical Olist Brazilian E-Commerce Public Dataset. Items, payments and latest answered valid reviews are aggregated separately before order-level joins. Delay compares calendar dates. Negative stage durations are excluded for that stage. Missing timestamps are left missing. Customer identity uses customer_unique_id. RFM scores use average percentile ranks in fifths, reversing recency. Active high value requires recency and monetary scores of at least four, historically inactive requires recency at most two, remaining customers with frequency score at least four are returning, and others are occasional. Statistical tests are two-sided where applicable, with α = 0.05. Review tests assess equal distributions across groups and zero rank association. The cohort test assesses independence of first-delivery timing and repeat status. Customer activity outside Olist and after the dataset closes is unobserved.")]
trend = query("select month,category,sum(price) sales from items join orders using(order_id) where value is not null group by month,category")
trend.to_csv(REPORT/"category_month.csv",index=False)
top = category.category.head(4)
wide = trend[trend.category.isin(top)].pivot(index="month",columns="category",values="sales").fillna(0)
ax = wide.plot(figsize=(10,4),ylabel="Delivered item sales (BRL)",title="Monthly sales of the four leading categories")
ax.figure.tight_layout()
ax.figure.savefig(REPORT/"category_month.png",dpi=150)
plt.close(ax.figure)
peak = wide.loc[monthly.sales.idxmax()]
sections.insert(1,("Category performance over time",f"In the peak sales month, {monthly.sales.idxmax()}, {peak.idxmax()} led the four largest historical categories with {money(peak.max())} in delivered sales. The monthly series assigns items to their purchase month."))
primary = results[3]
sections.insert(-1,("Follow-up sensitivity",f"Daily purchase counts fell from 187 on August 22 to four on August 30, followed by only 20 orders in September and October combined. July 31 is the conservative primary endpoint. October 17 is a sensitivity check. At 90 days the conservative estimate was {100*primary[-1]:+.2f} percentage points (p = {primary[3]:.3f}). At 60 days it was {100*results[4][-1]:+.2f} points (p = {results[4][3]:.3f}). Repeat purchases are rare. These historical differences cannot establish a causal retention effect."))
report = "# Olist customer retention and delivery performance\n\nSohail Khan and Mehran Ullah · Introduction to Data Analysis\n\n![Sales, delivery and satisfaction](findings.png)\n"
for title,body in sections:
    report += f"\n## {title}\n\n{body}\n"
    if title=="Category performance over time":
        report += "\n![Category sales by purchase month](category_month.png)\n"
    if title=="Purchases after delivery":
        report += "\nWindow | Late customers | Repeat | Other customers | Repeat | Difference (95% CI) | Excluded\n---|---:|---:|---:|---:|---:|---:\n"+"\n".join(cohorts)+"\n"
report += "\n## Statistical results\n\nTest | Customers | Statistic | p-value | Effect | Estimate\n---|---:|---:|---:|---|---:\n"
for name,n,stat,prob,effect,estimate in results:
    report += f"{name} | {n:,} | {stat:.4g} | {format(prob,'.3g') if prob else '<1e-300'} | {effect} | {estimate:.4f}\n"
report += "\nSource: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).\n"
(REPORT/"analysis.md").write_text(report,encoding="utf8")
deck = '<meta charset="utf-8"><title>Olist delivery and retention</title><style>body{margin:0;background:#f6f4ec;color:#163b40;font:clamp(20px,3vw,40px) Georgia}section{box-sizing:border-box;padding:8vh 10vw;min-height:100vh;break-after:page}h1{font:700 1.6em system-ui}p{line-height:1.45}img{max-width:100%;max-height:74vh}</style>'
deck += '<style>body{font-size:clamp(18px,2.4vw,34px)}section{display:grid;align-content:center}h1{margin:0}p{max-width:65ch}small{font:500 .65em system-ui;color:#476b6e}@media print{@page{size:landscape;margin:0}section{height:100vh}body{font-size:18pt}}</style>'
deck += '<section><small>Introduction to Data Analysis · Semester project</small><h1>Olist customer retention and delivery bottlenecks</h1><p>Sohail Khan and Mehran Ullah</p><p>How does delivery timing relate to reviews and subsequent purchasing?</p></section>'
for title,body in sections:
    if title in ("Purchases after delivery","Methods and limitations"):
        continue
    deck += f"<section><h1>{escape(title)}</h1><p>{escape(body)}</p></section>"
    if title=="Category performance over time":
        deck += '<section><h1>Category sales by purchase month</h1><img src="category_month.png" alt="Monthly sales of four leading categories"></section>'
deck += '<section><h1>Historical performance</h1><img src="findings.png" alt="Sales, regional delivery and review outcomes"></section>'
deck += '<section><h1>Operational priorities and lessons</h1><p>Investigate transit and promise accuracy in Bahia. Track customer reviews alongside lateness. Estimate repeat purchasing with a complete follow-up interval for every customer.</p><small>Historical associations · Brazilian E-Commerce Public Dataset by Olist, Kaggle · 2016–2018</small></section>'
(REPORT/"presentation.html").write_text(deck,encoding="utf8")
for name,title,sql in [
("01_quality","Data quality and integration","select order_status, count(*) orders, count(duration) usable_durations, count(delay) usable_delays from orders group by order_status"),
("02_eda","Sales and delivery trends","select month,count(*) orders,sum(value) delivered_sales,avg(delay) mean_delay from orders group by month"),
("03_customers","Historical RFM segmentation","select segment,count(*) customers,avg(recency) recency_days,avg(frequency) frequency,sum(monetary) sales from customers group by segment"),
("04_statistics","Delivery and subsequent purchases","select first_timing,count(repeat90) eligible,avg(repeat90) repeat_share from customers group by first_timing")]:
    book = nb.v4.new_notebook()
    setup = "from pathlib import Path\nimport sqlite3\nimport pandas as pd\nroot = Path.cwd()\nif root.name == 'notebooks': root = root.parent\nconn = sqlite3.connect(root/'data/olist.sqlite')"
    book.cells = [nb.v4.new_markdown_cell("# "+title),nb.v4.new_code_cell(setup),nb.v4.new_code_cell(f"pd.read_sql({sql!r},conn)")]
    if name=="04_statistics":
        book.cells.append(nb.v4.new_code_cell("pd.read_csv(root/'reports/tests.csv')"))
    nb.write(book,ROOT/"notebooks"/(name+".ipynb"))
from notebook_evidence import execute
execute()
print('Analysis, executed notebooks and presentation are ready.')
