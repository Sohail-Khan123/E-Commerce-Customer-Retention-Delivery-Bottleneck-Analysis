"""Add worked analyses to the four notebook introductions and run them in order."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
lessons = {
"01_quality": [
("Inspect the source tables and identify where a naïve join would multiply rows.", """inventory = pd.read_csv(root/'reports/inventory.csv')
display(inventory.groupby('table').agg(rows=('rows','first'), fields=('column','count'), duplicate_keys=('duplicate_key_rows','first')))
raw = root/'data/raw'
items = pd.read_csv(raw/'olist_order_items_dataset.csv')
payments = pd.read_csv(raw/'olist_order_payments_dataset.csv')
shared = items.order_id.value_counts().gt(1) & payments.order_id.value_counts().gt(1)
example = shared[shared].index[0]
left = items.query('order_id == @example')
right = payments.query('order_id == @example')
display(pd.Series({'items':len(left),'payment_rows':len(right),'raw_join_rows':len(left.merge(right,on='order_id')), 'item_sales':left.price.sum(),'payment_value':right.payment_value.sum()}))"""),
("Check missing milestones by status and inspect the cleaning exceptions. Each invalid interval is excluded only from the affected duration.", """display(pd.read_csv(root/'reports/quality_by_status.csv'))
display(pd.read_csv(root/'reports/quality_checks.csv'))
display(pd.read_csv(root/'reports/outlier_profile.csv'))""")],
"02_eda":[
("Compare monthly category sales, freight and fulfillment. Order-level freight is the sum of item freight.", """from IPython.display import Image
display(Image(filename=str(root/'reports/category_month.png')))
d = pd.read_sql('select * from orders where delay is not null',conn)
display(d[['sales','freight','duration','delay','review_score']].describe())
display(d[['freight','duration']].corr(method='spearman'))
display(pd.crosstab(d.timing,d.review_score,normalize='index').round(3))
display(d.groupby('month').agg(orders=('order_id','size'),late_share=('delay',lambda v:v.gt(0).mean()),review=('review_score','mean')).tail(12))"""),
("Compare seller locations using single-seller deliveries. Inspect volumes before interpreting differences.", """display(pd.read_sql('select seller_state,count(*) deliveries,avg(delay>0) late_share,avg(handling) handling_days,avg(transit) transit_days from orders join sellers on seller=seller_id where delay is not null group by seller_state order by deliveries desc limit 10',conn))""")],
"03_customers":[
("Reconstruct frequency, monetary value and recency from orders and compare with the stored customer features.", """o = pd.read_sql('select customer_unique_id,order_id,value,order_purchase_timestamp from orders',conn,parse_dates=['order_purchase_timestamp'])
g = o.groupby('customer_unique_id')
rfm = g.agg(frequency=('order_id','nunique'),monetary=('value','sum'),last=('order_purchase_timestamp','max'))
rfm['recency'] = (o.order_purchase_timestamp.max().normalize()-rfm['last'].dt.normalize()).dt.days
saved = pd.read_sql('select * from customers',conn).set_index('customer_unique_id').sort_index()
import numpy as np
for col in ['frequency','monetary','recency']:
    np.testing.assert_allclose(rfm[col],saved[col])
display(saved.groupby('frequency').agg(customers=('segment','size'),min_score=('frequency_score','min'),max_score=('frequency_score','max')).head(10))
display(saved.groupby('segment')[['recency','frequency','monetary']].median())""")],
"04_statistics":[
("Test the ordinal reviews using one eligible reviewed order per customer. The binary comparison uses late versus early or on-estimate delivery.", """from scipy import stats
r = pd.read_sql('select * from orders where delay is not null and review_score is not null order by order_purchase_timestamp,order_id',conn).drop_duplicates('customer_unique_id')
display(stats.mannwhitneyu(r.loc[r.delay.gt(0),'review_score'],r.loc[r.delay.le(0),'review_score']))
display(stats.kruskal(*(v.review_score for _,v in r.groupby('timing'))))
display(stats.spearmanr(r.delay,r.review_score))"""),
("Compare both observation endpoints and both follow-up windows. Each eligible customer contributes once per comparison.", """c = pd.read_sql('select * from customers',conn)
for field in ['full_window90','full_window60','repeat90','repeat60']:
    counts = pd.crosstab(c.first_timing.eq('Late'),c[field])
    test = stats.chi2_contingency(counts,correction=False)
    print(field, 'customers',counts.values.sum(),'smallest expected count',round(test.expected_freq.min(),1),'p',round(test.pvalue,4))
    display(counts)
display(pd.read_csv(root/'reports/tests.csv'))""")]
}

def execute():
    for stem,steps in lessons.items():
        path = ROOT/'notebooks'/(stem+'.ipynb')
        book = nbformat.read(path,as_version=4)
        book.cells = book.cells[:3]
        for prose,code in steps:
            book.cells.extend([nbformat.v4.new_markdown_cell(prose),nbformat.v4.new_code_cell(code)])
        NotebookClient(book,kernel_name='python3',timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute()
        nbformat.write(book,path)

if __name__=='__main__':
    execute()
