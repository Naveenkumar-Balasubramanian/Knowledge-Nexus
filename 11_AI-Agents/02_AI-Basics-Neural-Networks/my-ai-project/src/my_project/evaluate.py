"""evaluate.py - score the trained model ONCE on the test split it has never seen.

Values that matter: evaluate.threshold (probability cut-off for "fault").
Metrics:
  accuracy   share of all predictions that are right
  precision  of the rows we called "fault", how many really were faults
  recall     of the real faults, how many we caught   (for safety, usually the most important)
  f1         balance of precision and recall
Outputs: reports/metrics.json, reports/figures/confusion_matrix.png
"""
import json

import numpy as np

from .config import load_config, path_of, rel
from .predict import load_model, predict_proba


def metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": (tp + tn) / len(y_true), "precision": precision, "recall": recall, "f1": f1,
            "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn}}


def main() -> None:
    from .data import load_split
    cfg = load_config()
    x, y, names = load_split(cfg, "test")
    model = load_model(path_of(cfg, "model"))
    p = predict_proba(model, x, names)
    result = metrics(y, (p >= cfg["evaluate"]["threshold"]).astype(int))
    result["threshold"] = cfg["evaluate"]["threshold"]
    result["n_test"] = int(len(y))
    out = path_of(cfg, "metrics")
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("[evaluate] " + "  ".join(f"{k} {result[k]:.3f}" for k in ("accuracy", "precision", "recall", "f1")))
    print(f"[evaluate] confusion matrix {result['confusion_matrix']} -> {rel(out)}")
    plot_confusion(result["confusion_matrix"], path_of(cfg, "figures") / "confusion_matrix.png")


def plot_confusion(cm: dict, out) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    grid = np.array([[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]])
    out.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(4, 3.5))
    ax.imshow(grid, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, grid[i, j], ha="center", va="center", fontsize=14)
    ax.set_xticks([0, 1], ["predicted OK", "predicted fault"])
    ax.set_yticks([0, 1], ["actual OK", "actual fault"])
    ax.set_title("Test set confusion matrix")
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print(f"[evaluate] confusion matrix figure -> {rel(out)}")


if __name__ == "__main__":
    main()
