# Iris flower service

Names an Iris flower from four measurements.

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8080/predict?features=5.1,3.5,1.4,0.2

## Pages

| Page | Method | What it returns |
|------|--------|-----------------|
| `/` | GET | `{"status": "ok", "accuracy": <accuracy>}` |
| `/health` | GET | `{"status": "ok", "accuracy": <accuracy>}` |
| `/model` | GET | `{"name": "iris", "accuracy": <accuracy>}` |
| `/version` | GET | `{"version": 7}` |
| `/predict?features=...` | GET | `{"flower": "<name>", "probability": <p>}` or `{"error": "Give four numbers: /predict?features=5.1,3.5,1.4,0.2"}` (400 for wrong count or NaN/inf) |
| anything else | GET | `{"error": "Not found", "available": ["/", "/health", "/model", "/version", "/predict"]}` (404) |

Each /predict call appends its four numbers to /data/inputs.csv with the columns sepal_length, sepal_width, petal_length, petal_width. The Dockerfile creates /data owned by the app user and keeps it with VOLUME /data so the container can write the file.
