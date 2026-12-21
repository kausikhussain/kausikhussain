# Learned Knot — Deterministic Trefoil Coordinate Network

A compact, reproducible experiment connecting **machine learning** and **3D geometry**.

## Equation & Task
- **Inputs:** 128 uniform angles $t_i = 2\pi i / 128$ encoded as $(\cos t, \sin t)$.
- **Targets:**
  - $x(t) = \sin(t) + 2\sin(2t)$
  - $y(t) = \cos(t) - 2\cos(2t)$
  - $z(t) = -1.12\sin(3t)$
- **Network:** `2 → 32 → 32 → 3` MLP (`tanh`, `tanh`, `linear`), **1,251 parameters**, seed **`42`**.
- **Unseen Evaluation:** 128 halfway angles $t^{\text{val}}_i = t_i + \pi / 128$.

## What the Model Learned vs. What the Renderer Created
- **Learned by the MLP:** The continuous 3D centerline mapping $(\cos t, \sin t) \mapsto (x, y, z)$.
- **Created by the Renderer (`geometry.ts`):** Parallel-transported cross-section rings, perspective projection, depth sorting, occlusion, directional lighting, and iridescent cyan → violet → coral shading.

## Verified Checkpoints (`results.json`)
| Epoch | Train RMSE | Unseen Val RMSE | Max 3D Point Error |
| ---: | ---: | ---: | ---: |
| `0` | `1.417160` | `1.417160` | `3.22893` |
| `80` | `0.052082` | `0.052082` | `0.20737` |
| `320` | `0.011291` | `0.011291` | `0.03958` |
| `2400` | `0.002800` | `0.002800` | `0.00822` |

## Reproduce & Inspect Locally
```bash
python experiments/learned-knot/train.py     # Deterministic retrain (seed 42)
python experiments/learned-knot/verify.py    # Independent pure-Python RMSE cross-check
python -m http.server 4173                   # Open http://localhost:4173/experiments/learned-knot/viewer.html
```

*(Or open `experiments/learned-knot/viewer.html` directly — all checkpoint weights are embedded so it runs offline without CDN or server dependencies.)*
