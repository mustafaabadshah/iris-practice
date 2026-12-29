"""A small model that names an Iris flower from four measurements."""
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split


def train():
    """Train the model and return it with its score on rows it has not seen."""
    iris = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(iris.data, iris.target, random_state=0)
    model = LogisticRegression(max_iter=200)
    model.fit(x_train, y_train)
    return model, list(iris.target_names), float(model.score(x_test, y_test))
