import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestUI(unittest.TestCase):
    def launch(self, limit):
        page = AppTest.from_file(
            str(Path(__file__).with_name("app.py")), default_timeout=20
        ).run()
        self.assertFalse(page.exception)
        page.select_slider[0].set_value(limit)
        page.button[0].click().run()
        self.assertFalse(page.exception)
        self.assertFalse(page.error)
        return page

    def test_refinement(self):
        page = self.launch(2)
        r, folder, _, _ = page.session_state["run_data"]
        self.assertEqual(r["review_status"], "APPROVED")
        self.assertEqual(len(page.tabs), 6)
        self.assertEqual(len(page.selectbox[0].options), 12)
        self.assertEqual(len(page.get("download_button")), 3)
        page.selectbox[0].select(8).run()
        self.assertFalse(page.exception)
        self.assertEqual(folder, page.session_state["run_data"][1])
        self.assertTrue(any("median minutes" in x.value for x in page.text))

    def test_manual_review(self):
        page = self.launch(0)
        self.assertEqual(
            page.session_state["run_data"][0]["review_status"], "MANUAL_REVIEW_REQUIRED"
        )

    def test_empty_live(self):
        page = AppTest.from_file(
            str(Path(__file__).with_name("app.py")), default_timeout=20
        ).run()
        page.radio[0].set_value("Azure workflow").run()
        page.button[0].click().run()
        self.assertTrue(page.error)
        self.assertFalse(page.exception)
