"""A tiny web service for the model."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from model import train

model, names, accuracy = train()

ROUTES = ("/", "/health", "/model", "/version", "/predict")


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
                if len(values) != 4:
                    raise ValueError
            except (KeyError, ValueError):
                self.reply(400, {"error": "Give four numbers: /predict?features=5.1,3.5,1.4,0.2"})
                return
            self.reply(200, {"flower": str(names[model.predict([values])[0]])})
        else:
            self.reply(404, {"error": "Not found", "available": list(ROUTES)})


if __name__ == "__main__":
    print("Listening on port 8080", flush=True)
    HTTPServer(("", 8080), Handler).serve_forever()
