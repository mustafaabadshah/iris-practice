"""A tiny web service for the model."""
import json
import math
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from model import train

model, names, accuracy = train()

ROUTES = ("/", "/health", "/model", "/version", "/predict")

INPUTS_PATH = "/data/inputs.csv"
INPUT_COLUMNS = ["sepal_length", "sepal_width", "petal_length", "petal_width"]


def get_port():
    """Return the listening port from the PORT environment variable, or 8080."""
    return int(os.environ.get("PORT", 8080))


def log_input(values):
    """Append the four input numbers to INPUTS_PATH. Never raises."""
    try:
        directory = os.path.dirname(INPUTS_PATH)
        if directory:
            os.makedirs(directory, exist_ok=True)
        write_header = not os.path.exists(INPUTS_PATH)
        with open(INPUTS_PATH, "a", encoding="utf-8") as handle:
            if write_header:
                handle.write(",".join(INPUT_COLUMNS) + "\n")
            handle.write(",".join(repr(v) for v in values) + "\n")
    except OSError:
        pass


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/health"):
            self.reply(200, {"status": "ok", "accuracy": round(accuracy, 4)})
        elif url.path == "/model":
            self.reply(200, {"name": "iris", "accuracy": round(accuracy, 4)})
        elif url.path == "/version":
            self.reply(200, {"version": 7})
        elif url.path == "/predict":
            try:
                values = [float(x) for x in parse_qs(url.query)["features"][0].split(",")]
                if len(values) != 4 or not all(math.isfinite(v) for v in values):
                    raise ValueError
            except (KeyError, ValueError):
                self.reply(400, {"error": "Give four numbers: /predict?features=5.1,3.5,1.4,0.2"})
                return
            log_input(values)
            prediction = int(model.predict([values])[0])
            probabilities = model.predict_proba([values])[0]
            self.reply(200, {"flower": str(names[prediction]),
                             "probability": round(float(probabilities[prediction]), 3)})
        else:
            self.reply(404, {"error": "Not found", "available": list(ROUTES)})


if __name__ == "__main__":
    port = get_port()
    print(f"Listening on port {port}", flush=True)
    HTTPServer(("", port), Handler).serve_forever()
