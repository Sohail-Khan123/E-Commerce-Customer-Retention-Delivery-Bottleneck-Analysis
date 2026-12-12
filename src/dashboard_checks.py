"""Independent SQL expectations for the numbers displayed by Streamlit."""
import sqlite3
import numpy as np
from build import DB

def check(view,page,state):
    assert not view.exception
    metrics = {m.label:m.value for m in view.metric}
    with sqlite3.connect(DB) as db:
        args = (state,state)
        if page=='business':
            row = db.execute("""select count(*),sum(value),sum(case when value is not null then freight end),avg(value)
                from orders where (?='All' or customer_state=?)""",args).fetchone()
            assert list(metrics.values())==[f'{row[0]:,}',*[f'R$ {v:,.2f}' for v in row[1:]]]
        elif page=='retention':
            n,share = db.execute("""select count(*),avg(frequency>1) from customers where (?='All' or state=?)""",args).fetchone()
            assert list(metrics.values())==[f'{n:,}',f'{share:.2%}']
            rows = db.execute("""select case when first_timing='Late' then 'Late' else 'On time or early' end,
                count(*),avg(full_window90) from customers where full_window90 is not null and
                (?='All' or first_state=?) group by 1""",args).fetchall()
            displayed = view.dataframe[0].value
            for group,count,share in rows:
                np.testing.assert_allclose(displayed.loc[group],[count,share])
        else:
            clause = " from orders where delay is not null and (?='All' or customer_state=?)"
            share = db.execute("select avg(delay>0)"+clause,args).fetchone()[0]
            assert metrics['Late share']==f'{share:.2%}'
            shown = view.dataframe[0].value
            for col in ('delay','duration','handling','transit'):
                count,mean = db.execute(f"select count({col}),avg({col})"+clause,args).fetchone()
                ordered = db.execute(f"select {col}"+clause+f" and {col} is not null order by {col} limit ? offset ?",(*args,2-count%2,(count-1)//2)).fetchall()
                np.testing.assert_allclose(shown[col],[count,mean,np.mean(ordered)])
