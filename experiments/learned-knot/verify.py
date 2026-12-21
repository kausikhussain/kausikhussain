"""verify.py — Independently reloads weights.json and confirms RMSE on 128 unseen halfway angles."""

from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def matvec_tanh(x, W, b):
    # Pure Python (zero NumPy dependency) to cross-check independently!
    out = []
    for j in range(len(b)):
        s = b[j]
        for i in range(len(x)):
            s += x[i] * W[i][j]
        out.append(math.tanh(s))
    return out


def predict_point(weights: dict, t: float):
    x = [math.cos(t), math.sin(t)]
    h1 = matvec_tanh(x, weights["W1"], weights["b1"])
    h2 = matvec_tanh(h1, weights["W2"], weights["b2"])
    W3, b3 = weights["W3"], weights["b3"]
    return [b3[j] + sum(h2[i] * W3[i][j] for i in range(len(h2))) for j in range(3)]


def true_point(t: float):
    return [
        math.sin(t) + 2.0 * math.sin(2.0 * t),
        math.cos(t) - 2.0 * math.cos(2.0 * t),
        -1.12 * math.sin(3.0 * t),
    ]


def main() -> int:
    data = json.load(open(os.path.join(HERE, "weights.json"), encoding="utf-8"))
    results = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))

    n = data["n_val_unseen_halfway"]
    assert n == 128, f"Expected 128 val angles, got {n}"
    sq_sum = 0.0
    max_err = 0.0
    for c in data["checkpoints"]:
        s_sq = 0.0
        for i in range(n):
            t = 2.0 * math.pi * (i + 0.5) / n
            pred = predict_point(c["weights"], t)
            targ = true_point(t)
            err_sq = sum((pred[k] - targ[k]) ** 2 for k in range(3))
            s_sq += err_sq
        rmse = math.sqrt(s_sq / (n * 3))
        logged = c["val"]["coordinate_rmse"]
        diff = abs(rmse - logged)
        assert diff < 1e-4, f"Mismatch at epoch {c['epoch']}: {rmse} vs {logged}"
        print(f"  [OK] epoch {c['epoch']:4d}: independent val RMSE = {rmse:.6f} (recorded {logged:.6f})")

    final_rmse = results["final_val_rmse"]
    assert final_rmse < 0.05, f"Final RMSE too high: {final_rmse}"
    print(f"[PASS] All {len(data['checkpoints'])} checkpoints independently verified. Final RMSE = {final_rmse:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
