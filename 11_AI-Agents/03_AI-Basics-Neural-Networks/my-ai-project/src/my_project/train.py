"""train.py - the training loop: mini-batches, validation, early stopping, checkpoint, logging.

Values that matter (configs/train.yaml -> train.*):
  epochs, batch_size, learning_rate, l2, early_stopping_patience, log_every
Outputs:
  models/model.npz              best weights + scaler + feature names (the "checkpoint")
  reports/train_history.csv     train and validation loss per epoch
  reports/figures/loss_curve.png
"""
import csv

import numpy as np

from .config import load_config, path_of, rel
from .data import load_split
from .features import StandardScaler, engineer
from .model import MLP, bce_loss


def save_model(path, model: MLP, scaler: StandardScaler, names: list[str], cfg: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, W1=model.W1, b1=model.b1, W2=model.W2, b2=model.b2,
             mean=scaler.mean, std=scaler.std, names=np.array(names),
             activation=np.array(model.activation), add_ratio=np.array(cfg["features"]["add_ratio_feature"]))


def main() -> None:
    cfg = load_config()
    t, seed = cfg["train"], cfg["project"]["seed"]
    xtr, ytr, names = load_split(cfg, "train")
    xva, yva, _ = load_split(cfg, "val")
    xtr, feat_names = engineer(xtr, names, cfg)
    xva, _ = engineer(xva, names, cfg)
    scaler = StandardScaler().fit(xtr)                     # learn scaling on TRAIN only
    if cfg["features"].get("scaling", "standard") == "none":   # experiment: no scaling at all
        scaler.mean, scaler.std = np.zeros(xtr.shape[1]), np.ones(xtr.shape[1])
    xtr, xva = scaler.transform(xtr), scaler.transform(xva)

    m = cfg["model"]
    model = MLP(xtr.shape[1], m["hidden_units"], m["activation"], m["init_scale"], seed)
    print(f"[train] {len(xtr)} train / {len(xva)} val rows, {xtr.shape[1]} features, "
          f"{model.n_parameters()} parameters")

    rng = np.random.default_rng(seed)
    best, best_epoch, wait, history = np.inf, 0, 0, []
    for epoch in range(1, t["epochs"] + 1):
        order = rng.permutation(len(xtr))
        for start in range(0, len(xtr), t["batch_size"]):      # mini-batch gradient descent
            idx = order[start:start + t["batch_size"]]
            model.forward(xtr[idx])
            model.backward(ytr[idx], t["l2"])
            model.step(t["learning_rate"])
        tr_loss = bce_loss(model.forward(xtr), ytr)
        va_loss = bce_loss(model.forward(xva), yva)
        history.append((epoch, tr_loss, va_loss))
        if va_loss < best - 1e-5:                                # checkpoint the best model
            best, best_epoch, wait = va_loss, epoch, 0
            save_model(path_of(cfg, "model"), model, scaler, feat_names, cfg)
        else:
            wait += 1
        if epoch % t["log_every"] == 0 or epoch == 1:
            print(f"[train] epoch {epoch:4d}  train loss {tr_loss:.4f}  val loss {va_loss:.4f}")
        if wait >= t["early_stopping_patience"]:
            print(f"[train] early stop at epoch {epoch}: no val improvement for {wait} epochs")
            break
    print(f"[train] best val loss {best:.4f} at epoch {best_epoch} -> {rel(path_of(cfg, 'model'))}")

    hist = path_of(cfg, "history")
    hist.parent.mkdir(parents=True, exist_ok=True)
    with open(hist, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["epoch", "train_loss", "val_loss"])
        w.writerows(history)
    plot_history(history, path_of(cfg, "figures") / "loss_curve.png", best_epoch)


def plot_history(history, out, best_epoch) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    e, tr, va = zip(*history)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(6, 3.5))
    plt.plot(e, tr, label="train")
    plt.plot(e, va, label="validation")
    plt.axvline(best_epoch, ls="--", c="grey", label=f"best epoch {best_epoch}")
    plt.xlabel("epoch")
    plt.ylabel("loss (binary cross-entropy)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out, dpi=110)
    plt.close()
    print(f"[train] loss curve -> {rel(out)}")


if __name__ == "__main__":
    main()
