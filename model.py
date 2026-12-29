"""Load the model that train.py saved. Written by MercurivOps.

The data is kept outside GitHub, so the app and its tests use the saved model and its measured score.
"""
import json
from pathlib import Path

import numpy
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent


def train():
    """Return the saved model, the names it can answer with and its score on rows it had not seen."""
    saved = json.loads((HERE / "model.json").read_text(encoding="utf-8"))
    measured = json.loads((HERE / "metrics.json").read_text(encoding="utf-8"))
    model = LogisticRegression()
    model.coef_ = numpy.array(saved["coef"])
    model.intercept_ = numpy.array(saved["intercept"])
    model.classes_ = numpy.arange(len(saved["names"]))
    return model, saved["names"], measured["accuracy"]
