import unittest
import numpy as np
from ranker import features, predict, train
from tools_v3 import detect
import csv, json
from pathlib import Path
from collections import Counter


class ExtensionTests(unittest.TestCase):
    def test_dictionary(self):
        self.assertEqual(detect("C++, SQL PostgreSQL and C#"),["C#","C++","SQL"])
        self.assertEqual(detect("React to change. Excel in sales."),[])
    def test_pairwise(self):
        self.assertGreater(train(np.array([[1.,0.]]))[0],0)
        self.assertEqual(features([],set(),2)[0],[()])
        ads=[(["A","B"],.5),(["A","C"],.2)]
        self.assertEqual(predict(ads,{"A"},1,{})["Frequency"],("B",))
    def test_report(self):
        summary=json.loads(Path("summary_v3.json").read_text())
        totals=Counter()
        with open("holdout.csv",encoding="utf8") as f:
            for row in csv.DictReader(f):
                self.assertLessEqual(int(row["Gain"]),int(row["Ads"]))
                totals[row["Method"]]+=int(row["Gain"])
        self.assertEqual(totals,summary["totals"])
    def test_interface(self):
        from streamlit.testing.v1 import AppTest
        at=AppTest.from_file("app.py",default_timeout=90).run()
        at.button(key="research_link").click().run()
        at.button(key="holdout").click().run()
        self.assertFalse(at.exception)
        for role in at.sidebar.selectbox[0].options:
            at.sidebar.selectbox[0].select(role).run()
            self.assertFalse(at.exception)
        at.main.radio[0].set_value("Rank + text").run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.metric),3)

