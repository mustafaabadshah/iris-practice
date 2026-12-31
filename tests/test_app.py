import unittest
import threading
import time
import json
from urllib.error import HTTPError
from urllib.request import urlopen
from app import Handler, HTTPServer, accuracy

class TestApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 8081), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.daemon = True
        cls.thread.start()
        time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_home_page_accuracy(self):
        with urlopen("http://127.0.0.1:8081/") as response:
            data = json.loads(response.read().decode())
            self.assertEqual(response.status, 200)
            self.assertIn("accuracy", data)
            self.assertEqual(data["accuracy"], round(accuracy, 4))

    def test_version_endpoint(self):
        with urlopen("http://127.0.0.1:8081/version") as response:
            data = json.loads(response.read().decode())
            self.assertEqual(response.status, 200)
            self.assertEqual(data["version"], 7)

    def test_not_found_lists_available_pages(self):
        try:
            with urlopen("http://127.0.0.1:8081/nope") as response:
                status = response.status
                data = json.loads(response.read().decode())
        except HTTPError as error:
            status = error.code
            data = json.loads(error.read().decode())
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Not found")
        self.assertEqual(
            sorted(data["available"]),
            sorted(["/", "/health", "/model", "/version", "/predict"]),
        )
