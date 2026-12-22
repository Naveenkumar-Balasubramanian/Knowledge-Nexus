"""Metric tests: check the formulas on a case small enough to work out by hand."""
import numpy as np
import pytest

from my_project.evaluate import metrics


def test_metrics_by_hand():
    y_true = np.array([1, 1, 1, 0, 0, 0, 0, 0])
    y_pred = np.array([1, 1, 0, 1, 0, 0, 0, 0])      # tp=2 fn=1 fp=1 tn=4
    m = metrics(y_true, y_pred)
    assert m["confusion_matrix"] == {"tp": 2, "fp": 1, "fn": 1, "tn": 4}
    assert m["accuracy"] == pytest.approx(6 / 8)
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(2 / 3)
