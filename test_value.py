import pandas as pd
from run import synthetic,clean,features,outcome,WINDOW,cohort


def test_cutoff_and_zero_buyers():
    d,end = synthetic(120)
    cut = end-WINDOW
    a = features(d,cut)
    d.loc[d.day>=cut,'amount'] = 555
    pd.testing.assert_frame_equal(a,features(d,cut))
    y = outcome(d,cut,a.index)
    assert y.index.equals(a.index) and (y==0).any()
    assert cohort(d,end)[1,0]==1


def test_credits_duplicates_and_daily_grain():
    d = pd.DataFrame({'Customer ID':[2,2,2,2,None],'Invoice':['1','1','C1','2','3'],
                      'InvoiceDate':['2021-01-01']*5,'Quantity':[1,1,-1,2,9],'Price':[3]*5})
    assert clean(d).amount.tolist()==[9]


def test_end_exclusive():
    day = pd.Timestamp('2024-04-01')
    d = pd.DataFrame(dict(id=[1,1],day=[day,day+WINDOW],amount=[5,10]))
    assert outcome(d,day,[1,2]).tolist()==[5,0]
