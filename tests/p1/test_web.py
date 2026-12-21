import unittest

from web.app.minimal import app


class WebServiceTest(unittest.TestCase):
    def test_home(self):
        response = app.test_client().get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"AtlasLog", response.data)

    def test_unknown_route(self):
        self.assertEqual(app.test_client().get("/missing").status_code, 404)

    def test_home_rejects_post(self):
        self.assertEqual(app.test_client().post("/").status_code, 405)
