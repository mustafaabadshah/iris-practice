import unittest
import threading
import time
import json
from urllib.error import HTTPError
from urllib.error import HTTPError
import os
import shutil
import tempfile
from urllib.request import urlopen
import app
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

    def test_predict_rejects_nan(self):
        with self.assertRaises(HTTPError) as ctx:
            urlopen("http://127.0.0.1:8081/predict?features=nan,3.5,1.4,0.2")
        self.assertEqual(ctx.exception.code, 400)

    def test_predict_rejects_inf(self):
        with self.assertRaises(HTTPError) as ctx:
            urlopen("http://127.0.0.1:8081/predict?features=5.1,3.5,1.4,inf")
        self.assertEqual(ctx.exception.code, 400)

    def test_predict_probability(self):
        with urlopen("http://127.0.0.1:8081/predict?features=5.1,3.5,1.4,0.2") as response:
            data = json.loads(response.read().decode())
            self.assertEqual(response.status, 200)
            self.assertIn("probability", data)
            probability = data["probability"]
            self.assertIsInstance(probability, float)
            self.assertGreaterEqual(probability, 0.0)
            self.assertLessEqual(probability, 1.0)
            self.assertEqual(probability, round(probability, 3))

    def test_predict_logs_inputs_to_csv(self):
        temp_dir = tempfile.mkdtemp()
        original_path = app.INPUTS_PATH
        app.INPUTS_PATH = os.path.join(temp_dir, "inputs.csv")
        try:
            with urlopen("http://127.0.0.1:8081/predict?features=5.1,3.5,1.4,0.2") as response:
                self.assertEqual(response.status, 200)
            with open(app.INPUTS_PATH, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
            self.assertEqual(lines[0], "sepal_length,sepal_width,petal_length,petal_width")
            self.assertEqual(lines[1], "5.1,3.5,1.4,0.2")
        finally:
            app.INPUTS_PATH = original_path
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_port_defaults_to_8080(self):
        original = os.environ.pop("PORT", None)
        try:
            self.assertEqual(app.get_port(), 8080)
        finally:
            if original is not None:
                os.environ["PORT"] = original

    def test_port_from_environment(self):
        original = os.environ.get("PORT")
        os.environ["PORT"] = "8090"
        try:
            self.assertEqual(app.get_port(), 8090)
        finally:
            if original is None:
                del os.environ["PORT"]
            else:
                os.environ["PORT"] = original
