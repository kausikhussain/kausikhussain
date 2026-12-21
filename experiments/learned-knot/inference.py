"""inference.py — Minimal reproducible forward pass for Learned Knot (2 -> 32 -> 32 -> 3)."""

import json, math

with open("experiments/learned-knot/weights.json", encoding="utf-8") as f:
    MODEL = json.load(f)

def _tanh_layer(x, W, b):
    return [math.tanh(b[j] + sum(x[i] * W[i][j] for i in range(len(x)))) for j in range(len(b))]

def predict_knot(t: float, weights: dict = MODEL["final_weights"]) -> tuple[float, float, float]:
    h1 = _tanh_layer([math.cos(t), math.sin(t)], weights["W1"], weights["b1"])
    h2 = _tanh_layer(h1, weights["W2"], weights["b2"])
    W3, b3 = weights["W3"], weights["b3"]
    return tuple(b3[j] + sum(h2[i] * W3[i][j] for i in range(len(h2))) for j in range(3))
