import unittest
from engine import load, portfolios, graph, gain


class Tests(unittest.TestCase):
    def test_complements(self):
        ads = [["A","B"]]*2 + [["C","D","E"]]*3
        before, gaps, methods = portfolios(ads, set(), 2)
        self.assertEqual(before, 0)
        self.assertEqual(gain(gaps, set(methods["Coverage"])), 2)
        self.assertEqual(gain(gaps, set(methods["Frequency"])), 0)
        self.assertEqual(graph(ads)[1]["A","B"], 2)

    def test_complete(self):
        self.assertEqual(portfolios([["SQL"]], {"SQL"}, 3)[:2], (1, {}))

    def test_export(self):
        rows = load()
        self.assertEqual(len(rows), 1500)
        self.assertTrue(all(a and len(a)==len(set(a)) and f in range(5) for _,f,a,_ in rows))

    def test_app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("app.py", default_timeout=45).run()
        self.assertFalse(app.exception)
        app.button(key="research_link").click().run()
        app.button(key="methods").click().run()
        self.assertEqual(len(app.metric), 3)
        for role in app.sidebar.selectbox[0].options:
            app.sidebar.selectbox[0].select(role).run()
            self.assertFalse(app.exception)
        app.main.radio[0].set_value("Light prior").run()
        self.assertFalse(app.exception)
        app.slider[0].set_value(1).run()
        app.multiselect[0].set_value([]).run()
        self.assertFalse(app.exception)
        app.multiselect[0].set_value(app.multiselect[0].options).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[2].value, "+0")


