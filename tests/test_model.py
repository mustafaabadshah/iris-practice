import pytest
from model import train


def test_model_accuracy():
    _, _, accuracy = train()
    assert accuracy >= 0.90, f"Model accuracy {accuracy} is below 90%"
