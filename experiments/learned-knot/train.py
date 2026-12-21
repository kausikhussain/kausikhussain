"""
train.py — Deterministic 2 -> 32 -> 32 -> 3 tanh coordinate network ("Learned Knot").

Samples 128 angles uniformly on [0, 2*pi), encodes each angle as (cos t, sin t),
and trains with Adam in pure NumPy to predict the parametric trefoil knot:
    x(t) = sin(t) + 2*sin(2t)
    y(t) = cos(t) - 2*cos(2t)
    z(t) = -1.12*sin(3t)

Evaluates coordinate RMSE on 128 unseen halfway angles t_val = t + pi/128.
Saves weights, 4 real training checkpoints, hyperparameters, seed, and metrics.
"""

from __future__ import annotations

import json
import math
import os
import numpy as np

SEED = 42
N_SAMPLES = 128
EPOCHS = 2400
LR = 0.015
CHECKPOINT_EPOCHS = [0, 80, 320, 2400]
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def target_trefoil(t: np.ndarray) -> np.ndarray:
    x = np.sin(t) + 2.0 * np.sin(2.0 * t)
    y = np.cos(t) - 2.0 * np.cos(2.0 * t)
    z = -1.12 * np.sin(3.0 * t)
    return np.stack([x, y, z], axis=1)


def encode(t: np.ndarray) -> np.ndarray:
    return np.stack([np.cos(t), np.sin(t)], axis=1)


def init_params(rng: np.random.Generator) -> dict:
    # Xavier / Glorot uniform initialization for tanh layers
    def gl(fi: int, fo: int) -> np.ndarray:
        lim = math.sqrt(6.0 / (fi + fo))
        return rng.uniform(-lim, lim, size=(fi, fo))

    return {
        "W1": gl(2, 32), "b1": np.zeros(32),
        "W2": gl(32, 32), "b2": np.zeros(32),
        "W3": gl(32, 3), "b3": np.zeros(3),
    }


def forward(p: dict, X: np.ndarray):
    z1 = X @ p["W1"] + p["b1"]
    h1 = np.tanh(z1)
    z2 = h1 @ p["W2"] + p["b2"]
    h2 = np.tanh(z2)
    out = h2 @ p["W3"] + p["b3"]
    return out, (X, h1, h2)


def backward(p: dict, cache, y_hat: np.ndarray, y: np.ndarray) -> dict:
    X, h1, h2 = cache
    n = float(len(X))
    d_out = (2.0 / (n * 3.0)) * (y_hat - y)
    dW3 = h2.T @ d_out
    db3 = d_out.sum(axis=0)
    dh2 = d_out @ p["W3"].T
    dz2 = dh2 * (1.0 - h2 * h2)
    dW2 = h1.T @ dz2
    db2 = dz2.sum(axis=0)
    dh1 = dz2 @ p["W2"].T
    dz1 = dh1 * (1.0 - h1 * h1)
    dW1 = X.T @ dz1
    db1 = dz1.sum(axis=0)
    return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2, "W3": dW3, "b3": db3}


def metrics(pred: np.ndarray, target: np.ndarray) -> dict:
    diff = pred - target
    coord_rmse = float(np.sqrt(np.mean(diff ** 2)))
    per_axis = [float(np.sqrt(np.mean(diff[:, k] ** 2))) for k in range(3)]
    max_err = float(np.max(np.linalg.norm(diff, axis=1)))
    return {
        "coordinate_rmse": round(coord_rmse, 6),
        "rmse_xyz": [round(v, 6) for v in per_axis],
        "max_point_error": round(max_err, 6),
    }


def serialize_params(p: dict) -> dict:
    return {k: np.round(v, 6).tolist() for k, v in p.items()}


def main() -> None:
    rng = np.random.default_rng(SEED)
    t_train = np.linspace(0.0, 2.0 * np.pi, N_SAMPLES, endpoint=False)
    t_val = t_train + (np.pi / N_SAMPLES)

    X_train, Y_train = encode(t_train), target_trefoil(t_train)
    X_val, Y_val = encode(t_val), target_trefoil(t_val)

    params = init_params(rng)
    # Adam state
    m = {k: np.zeros_like(v) for k, v in params.items()}
    v = {k: np.zeros_like(v) for k, v in params.items()}
    beta1, beta2, eps = 0.9, 0.999, 1e-8

    checkpoints = []
    loss_curve = []

    def record(ep: int) -> None:
        tr_pred, _ = forward(params, X_train)
        va_pred, _ = forward(params, X_val)
        tr_m = metrics(tr_pred, Y_train)
        va_m = metrics(va_pred, Y_val)
        entry = {
            "epoch": ep,
            "train": tr_m,
            "val": va_m,
            "weights": serialize_params(params),
            "val_sample_points": np.round(va_pred, 5).tolist(),
        }
        checkpoints.append(entry)
        print(f"  epoch {ep:4d} | train RMSE={tr_m['coordinate_rmse']:.5f} | val RMSE={va_m['coordinate_rmse']:.5f} | max={va_m['max_point_error']:.5f}")

    for ep in range(EPOCHS + 1):
        if ep in CHECKPOINT_EPOCHS:
            record(ep)
        if ep == EPOCHS:
            break
        pred, cache = forward(params, X_train)
        if ep % 20 == 0:
            loss_curve.append({"epoch": ep, "mse": round(float(np.mean((pred - Y_train) ** 2)), 6)})
        grads = backward(params, cache, pred, Y_train)
        step = ep + 1
        # Mild cosine decay for crisp final convergence
        lr_t = LR * (0.15 + 0.85 * 0.5 * (1.0 + math.cos(math.pi * ep / EPOCHS)))
        for k in params:
            m[k] = beta1 * m[k] + (1.0 - beta1) * grads[k]
            v[k] = beta2 * v[k] + (1.0 - beta2) * (grads[k] ** 2)
            mh = m[k] / (1.0 - beta1 ** step)
            vh = v[k] / (1.0 - beta2 ** step)
            params[k] = params[k] - lr_t * mh / (np.sqrt(vh) + eps)

    param_count = int(sum(arr.size for arr in params.values()))
    bundle = {
        "name": "Learned Knot",
        "architecture": [2, 32, 32, 3],
        "activations": ["tanh", "tanh", "linear"],
        "parameter_count": param_count,
        "seed": SEED,
        "optimizer": "Adam (beta1=0.9, beta2=0.999, cosine lr decay)",
        "learning_rate_initial": LR,
        "epochs": EPOCHS,
        "n_train": N_SAMPLES,
        "n_val_unseen_halfway": N_SAMPLES,
        "target_equation": {
            "x": "sin(t) + 2*sin(2*t)",
            "y": "cos(t) - 2*cos(2*t)",
            "z": "-1.12*sin(3*t)",
        },
        "train_points": np.round(Y_train, 5).tolist(),
        "train_angles": np.round(t_train, 6).tolist(),
        "val_angles": np.round(t_val, 6).tolist(),
        "val_targets": np.round(Y_val, 5).tolist(),
        "loss_curve": loss_curve,
        "checkpoints": checkpoints,
        "final_weights": serialize_params(params),
    }

    w_path = os.path.join(OUT_DIR, "weights.json")
    with open(w_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(bundle, f, separators=(",", ":"))

    results = {
        "architecture": bundle["architecture"],
        "parameter_count": param_count,
        "seed": SEED,
        "epochs": EPOCHS,
        "n_train": N_SAMPLES,
        "n_val": N_SAMPLES,
        "checkpoints": [
            {"epoch": c["epoch"], "train": c["train"], "val": c["val"]}
            for c in checkpoints
        ],
        "final_val_rmse": checkpoints[-1]["val"]["coordinate_rmse"],
        "final_val_rmse_xyz": checkpoints[-1]["val"]["rmse_xyz"],
        "final_max_point_error": checkpoints[-1]["val"]["max_point_error"],
    }
    r_path = os.path.join(OUT_DIR, "results.json")
    with open(r_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2)
    print(f"[OK] Saved {w_path} ({os.path.getsize(w_path)} B) and {r_path}")


if __name__ == "__main__":
    main()
