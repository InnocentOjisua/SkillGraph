import unittest
from planner import explain,make_report
from streamlit.testing.v1 import AppTest

class PlannerTests(unittest.TestCase):
    def test_overlap(self):
        r=explain([["X","A"],["A","B"],["B"],["X"]],{"X"},2)
        self.assertEqual((r["before"],r["extra"]),(1,3))
        self.assertEqual(r["evidence"],[("A",2,1,1),("B",2,1,1)])
        self.assertIn("A + B", make_report("Role","Sample","All",{"X"},2,4,r))
        self.assertFalse(explain([["A","B"]],set(),1)["chosen"])
    def test_ui(self):
        at=AppTest.from_file("app.py",default_timeout=60).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.selectbox[0].options),23)
        self.assertFalse(at.tabs)
        at.button(key="generate").click().run()
        self.assertTrue(at.warning)
        at.selectbox[0].select("Web Developer").run()
        at.multiselect[0].set_value(["Python"]).run()
        at.radio[0].set_value(3).run()
        at.button(key="market_link").click().run()
        self.assertEqual(at.selectbox(key="analysis_job").value,"Data Analyst")
        self.assertEqual(len(at.selectbox(key="analysis_job").options),23)
        self.assertTrue(any("203 of 289" in el.value for el in at.markdown))
        at.selectbox(key="analysis_job").select("Software Engineer").run()
        self.assertFalse(at.exception)
        at.button(key="home").click().run()
        self.assertEqual(at.multiselect[0].value,["Python"])
        self.assertEqual(at.radio[0].value,3)
        self.assertFalse(at.tabs)
        at.button(key="generate").click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any("Treat this as a starting point" in item.value for item in at.markdown))
        at.selectbox[1].select(20).run()
        self.assertFalse(at.exception)
        at.button(key="edit").click().run()
        self.assertEqual(at.multiselect[0].value,["Python"])
        self.assertEqual(at.radio[0].value,3)
        self.assertEqual(at.selectbox[0].value,"Web Developer")
        at.selectbox[0].select("Data Analyst").run()
        at.selectbox[1].select(at.selectbox[1].options[1]).run()
        at.multiselect[0].set_value(at.multiselect[0].options).run()
        at.button(key="generate").click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any("already cover all" in item.value for item in at.markdown))
        at.button(key="market_link").click().run()
        self.assertEqual(at.selectbox(key="analysis_job").value,"Software Engineer")
        at.button(key="return_plan").click().run()
        self.assertTrue(at.tabs)
        self.assertFalse(at.exception)


    def test_home_from_every_view(self):
        at=AppTest.from_file("app.py",default_timeout=60).run()
        at.selectbox(key="target_role").select("Data Scientist").run()
        at.selectbox(key="industry_Data Scientist").select("Banking").run()
        at.multiselect(key="known_tools").set_value(["AWS","HTML","MS Project","WordPress"]).run()
        at.radio(key="tool_limit").set_value(3).run()
        for view in (None, "market", "research", "methods", "holdout"):
            at.button(key="generate").click().run()
            if view:
                at.button(key="market_link" if view=="market" else "research_link").click().run()
                if view in ("methods","holdout"):
                    at.button(key=view).click().run()
                self.assertFalse(at.exception)
            at.button(key="home").click().run()
            self.assertFalse(at.exception)
            self.assertFalse(at.tabs)
            self.assertEqual(at.selectbox(key="target_role").value,"Data Scientist")
            self.assertEqual(at.selectbox(key="industry_Data Scientist").value,"Banking")
            self.assertEqual(len(at.multiselect(key="known_tools").value),4)
            self.assertEqual(at.radio(key="tool_limit").value,3)

    def test_banking_predictions_respond_to_user_and_data(self):
        from engine import load
        ads=[a for r,_,a,industries in load() if r=="Data Scientist" and "Banking" in industries]
        known={"AWS","HTML","MS Project","WordPress"}
        plan=explain(ads,known,3)
        self.assertEqual(plan["unobserved"],known-{"AWS"})
        self.assertEqual((plan["chosen"],plan["extra"]),({"Python","SQL"},1))
        self.assertEqual(explain(ads,known,1)["extra"],0)
        updated=explain(ads,known|{"Python","SQL"},3)
        self.assertEqual((updated["before"],updated["chosen"]),(1,{"NumPy","Pandas"}))
        remaining=[a for a in ads if set(a)!={"SQL","Python"}]
        self.assertEqual(explain(remaining,known,3)["extra"],0)
        report=make_report("Data Scientist","April 2024","Banking",known,3,len(ads),plan)
        self.assertIn("Small sample of 4",report)
        self.assertIn("No detected mentions",report)

    def test_cloud_explanation(self):
        import json
        from pathlib import Path
        from planner import reason
        rows=json.loads(Path("model_v3.json").read_text())["roles"]["Cloud Engineer"]["rows"]
        result=explain([ad for ad,_ in rows],{"HubSpot","MS Project","PowerPoint"},2)
        self.assertEqual(result["chosen"],{"Azure","Linux"})
        self.assertIn("Azure was the only tool you were missing in 2 ads",reason(result))
        self.assertIn("Linux was the only one missing in 1 more",reason(result))

    def test_related_counts(self):
        from planner import related_counts
        import json
        from pathlib import Path
        rows=json.loads(Path("model_v3.json").read_text())["roles"]["Cloud Engineer"]["rows"]
        ads=[ad for ad,_ in rows]
        self.assertEqual(related_counts(ads,"Azure",10),[("Terraform",13),("AWS",12),("Python",11)])
        self.assertEqual(related_counts(ads,"Azure",20),[])
        self.assertEqual(related_counts([["A","B","B"],["B"]],"A",1),[("B",1)])
