import os
import tempfile
import unittest

from main import app


class CrossSitePostTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        original = app.config["DATABASE"]
        self.addCleanup(app.config.__setitem__, "DATABASE", original)
        app.config["DATABASE"] = os.path.join(tmp.name, "todos.sqlite3")
        self.client = app.test_client()

    def post(self, path, site=None, **data):
        headers = {"Sec-Fetch-Site": site} if site else {}
        return self.client.post(path, data=data, headers=headers)

    def test_foreign_posts_are_rejected_and_change_nothing(self):
        self.post("/todos", title="Keep me")
        self.post("/todos/1/toggle")
        paths = ["/todos", "/todos/1/toggle", "/todos/1/delete", "/todos/clear-completed"]
        for site in ("cross-site", "same-site"):
            for path in paths:
                with self.subTest(site=site, path=path):
                    self.assertEqual(self.post(path, site, title="Injected").status_code, 403)
        page = self.client.get("/?view=completed").text
        self.assertIn("Keep me", page)
        self.assertNotIn("Injected", self.client.get("/").text)

    def test_own_and_headerless_posts_are_allowed(self):
        for site in ("same-origin", "none", None):
            with self.subTest(site=site):
                title = f"Task from {site}"
                self.assertEqual(self.post("/todos", site, title=title).status_code, 302)
                self.assertIn(title, self.client.get("/").text)

    def test_cross_site_links_still_open_the_page(self):
        response = self.client.get("/", headers={"Sec-Fetch-Site": "cross-site"})
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
