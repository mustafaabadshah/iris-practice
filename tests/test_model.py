from model import train


def test_model_accuracy_at_least_90_percent():
    _, _, accuracy = train()
    assert accuracy >= 0.90
