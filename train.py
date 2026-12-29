"""Train the model from data/data.csv and save it as plain JSON. Written by MercurivOps.

The last column of the data is the answer; every other column is a number. Run `python train.py`
to write model.json and metrics.json, or `python train.py --print` to only print them.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

DATA = Path("data/data.csv")


def train():
    with DATA.open(newline="", encoding="utf-8") as file:
        rows = [row for row in csv.reader(file) if row][1:]
    values = [[float(value) for value in row[:-1]] for row in rows]
    answers = [row[-1] for row in rows]
    names = sorted(set(answers))
    labels = [names.index(answer) for answer in answers]
    x_train, x_test, y_train, y_test = train_test_split(values, labels, random_state=0)
    model = LogisticRegression(max_iter=200).fit(x_train, y_train)
    accuracy = round(float(model.score(x_test, y_test)), 4)
    saved = {"names": names, "coef": model.coef_.tolist(), "intercept": model.intercept_.tolist()}
    measured = {"accuracy": accuracy, "rows": len(rows), "data_md5": hashlib.md5(DATA.read_bytes()).hexdigest()}
    return saved, measured


if __name__ == "__main__":
    saved, measured = train()
    if "--print" in sys.argv:
        print(json.dumps({"model": saved, "metrics": measured}))
    else:
        Path("model.json").write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
        Path("metrics.json").write_text(json.dumps(measured, indent=2) + "\n", encoding="utf-8")
