import unittest, random, json, tempfile
from pathlib import Path
from engine import portfolios
from review4 import metrics,read_labels
from robust4 import choose

class Checks(unittest.TestCase):
    def test_match(self):
        rng=random.Random(43)
        for _ in range(60):
            ads=[rng.sample(list("ABCDEFG"),rng.randrange(1,6)) for i in range(12)]
            known=set(rng.sample(list("ABC"),2))
            for k in (1,2,3):
                old=portfolios(ads,known,k)[2]
                self.assertEqual(choose(ads,known,k),(set(old["Frequency"]),set(old["Coverage"])))
    def test_review(self):
        rows={"A001":("key",{"SQL","Python"})}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"x.csv"
            header="ID,Reviewed,Required,Preferred,Optional,Unspecified,Notes\n"
            p.write_text(header+"A001,yes,SQL,Excel,,,\n")
            self.assertEqual(metrics(rows,read_labels(p,rows))["f1"],0.5)
            for invalid in ("A001,,SQL,Excel,,,","A001,yes,SQL,SQL,,,","A001,yes,Invalid,,,,"):
                p.write_text(header+invalid)
                with self.assertRaises(ValueError):read_labels(p,rows)
    def test_match_summary(self):
        d=json.loads(Path("robustness.json").read_text())
        orig=d["Original"]
        self.assertEqual([orig["difference"],*orig["interval"]],json.loads(Path("summary_v3.json").read_text())["secondary"])
        self.assertEqual(d["task_counts"]["0.45"],314)

