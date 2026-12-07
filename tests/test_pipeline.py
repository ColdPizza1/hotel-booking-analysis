"""python -m unittest discover -s tests -v (po przygotowaniu danych)."""
import unittest
import numpy as np
import pandas as pd
from src.eda import cramers_v
from src.train import load
from src.preprocessing import normalize_types, preprocessor
from src.config import TARGET, GROUP, LEAKAGE
from src.evaluation import metrics
from src.data_dictionary import ROWS

class PipelineTests(unittest.TestCase):
    def test_dictionary(self):
        self.assertEqual(len(ROWS),33)
        self.assertEqual(len({r[0] for r in ROWS}),33)

    def test_cramers_v(self):
        x=['a']*50+['b']*50
        self.assertAlmostEqual(cramers_v(x,x),1)
        self.assertEqual(cramers_v(x,['a','b']*50),0)
        self.assertTrue(np.isnan(cramers_v(x,['a']*100)))

    def test_pipeline_handles_unseen_category(self):
        train=normalize_types(pd.DataFrame({'agent':[1.,2.,np.nan],'adr':[10.,20.,np.nan]}))
        test=normalize_types(pd.DataFrame({'agent':[99.,np.nan],'adr':[np.nan,40.]}))
        transformer=preprocessor(train,scale=True).fit(train)
        a=transformer.transform(test)
        self.assertEqual(a.shape[0],2)
        self.assertTrue(np.isfinite(a.toarray() if hasattr(a,'toarray') else a).all())
        median=transformer.named_transformers_['numeric'].named_steps['impute'].statistics_[0]
        self.assertEqual(median,15.)

    def test_metrics(self):
        result=metrics([0,0,1,1],[0,1,0,1],[.1,.8,.2,.9])
        self.assertEqual(result['f1'],.5)
        self.assertEqual([result[k] for k in ['tn','fp','fn','tp']],[1,1,1,1])

    def test_prepared_data(self):
        tr,te,info=load()
        self.assertFalse(set(tr[GROUP])&set(te[GROUP]))
        self.assertFalse(set(LEAKAGE)&set(tr))
        self.assertEqual(len(tr)+len(te),info['rows_after_cleaning'])
        self.assertEqual(len(info['features']),27)
        self.assertEqual(set(tr[TARGET]),{0,1})
        self.assertEqual(set(te[TARGET]),{0,1})
        self.assertAlmostEqual(len(te)/(len(tr)+len(te)),.2,delta=.03)
        self.assertAlmostEqual(tr[TARGET].mean(),te[TARGET].mean(),delta=.03)

if __name__=='__main__': unittest.main()
