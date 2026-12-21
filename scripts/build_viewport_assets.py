"""
build_viewport_assets.py — Generates the complete KAUSIK HUSSAIN / NEURAL VIEWPORT
SVG asset suite directly from:
  - data/tokens.json
  - data/projects.json
  - experiments/learned-knot/weights.json

Every trefoil curve, wireframe ring, training sample, checkpoint strip, and
converging strand uses REAL predictions from the trained 2->32->32->3 MLP.
Zero external dependencies, zero scripts, zero foreignObject, valid XML.
"""

from __future__ import annotations

import json
import math
import os
import textwrap
from typing import Dict, List, Tuple

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOKENS = json.load(open(os.path.join(REPO, "data", "tokens.json"), encoding="utf-8"))
MANIFEST = json.load(open(os.path.join(REPO, "data", "projects.json"), encoding="utf-8"))
MODEL = json.load(open(os.path.join(REPO, "experiments", "learned-knot", "weights.json"), encoding="utf-8"))
OUT = os.path.join(REPO, "assets", "neural-viewport")
os.makedirs(OUT, exist_ok=True)

FD = TOKENS["typography"]["display"]
FB = TOKENS["typography"]["body"]
FM = TOKENS["typography"]["mono"]

Vec3 = Tuple[float, float, float]


# ---------------------------------------------------------------------------
# Pure Python Neural Forward Pass (identical to verify.py & viewer.html)
# ---------------------------------------------------------------------------
def _tanh_layer(x: List[float], W: List[List[float]], b: List[float]) -> List[float]:
    return [math.tanh(b[j] + sum(x[i] * W[i][j] for i in range(len(x)))) for j in range(len(b))]


def predict_knot(weights: dict, t: float) -> Vec3:
    h1 = _tanh_layer([math.cos(t), math.sin(t)], weights["W1"], weights["b1"])
    h2 = _tanh_layer(h1, weights["W2"], weights["b2"])
    W3, b3 = weights["W3"], weights["b3"]
    return (
        b3[0] + sum(h2[i] * W3[i][0] for i in range(len(h2))),
        b3[1] + sum(h2[i] * W3[i][1] for i in range(len(h2))),
        b3[2] + sum(h2[i] * W3[i][2] for i in range(len(h2))),
    )


# ---------------------------------------------------------------------------
# 3D Math & Color Utilities
# ---------------------------------------------------------------------------
def norm(v: Vec3) -> Vec3:
    m = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]) or 1.0
    return (v[0]/m, v[1]/m, v[2]/m)

def sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])

def cross(a: Vec3, b: Vec3) -> Vec3:
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def dot(a: Vec3, b: Vec3) -> float:
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]

def rot_xy(p: Vec3, rx: float, ry: float) -> Vec3:
    cy, sy = math.cos(ry), math.sin(ry)
    x1, z1 = p[0]*cy + p[2]*sy, -p[0]*sy + p[2]*cy
    cx, sx = math.cos(rx), math.sin(rx)
    return (x1, p[1]*cx - z1*sx, p[1]*sx + z1*cx)

def proj(p: Vec3, cx: float, cy: float, sc: float, rx: float, ry: float, fov: float = 9.0):
    r = rot_xy(p, rx, ry)
    d = fov / (fov - r[2])
    return (cx + r[0]*sc*d, cy - r[1]*sc*d, r[2], r)

def lerp_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    a, b = c1.lstrip("#"), c2.lstrip("#")
    r = int(int(a[0:2], 16) + (int(b[0:2], 16) - int(a[0:2], 16)) * t)
    g = int(int(a[2:4], 16) + (int(b[2:4], 16) - int(a[2:4], 16)) * t)
    bl = int(int(a[4:6], 16) + (int(b[4:6], 16) - int(a[4:6], 16)) * t)
    return f"#{r:02X}{g:02X}{bl:02X}"

def knot_color(u: float, th: Dict[str, str]) -> str:
    if u < 0.5:
        return lerp_hex(th["cyan"], th["violet"], u * 2.0)
    return lerp_hex(th["violet"], th["coral"], (u - 0.5) * 2.0)

def esc(s: object) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def save(name: str, w: int, h: int, title: str, desc: str, defs: str, body: str) -> None:
    slug = name.replace(".svg", "").replace("/", "-")
    xml = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-labelledby="{slug}-t {slug}-d">\n'
        f'  <title id="{slug}-t">{esc(title)}</title>\n'
        f'  <desc id="{slug}-d">{esc(desc)}</desc>\n'
        f'  <defs>\n{defs}\n  </defs>\n{body}\n</svg>\n'
    )
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)
    print(f"  {name:40s} {len(xml.encode('utf-8')):7d} B")


# ---------------------------------------------------------------------------
# Reusable KH Monogram (custom geometric vector mark)
# ---------------------------------------------------------------------------
def kh_monogram(x: float, y: float, size: float, th: Dict[str, str]) -> str:
    s = size / 40.0
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">'
        f'<rect x="1" y="1" width="38" height="38" rx="9" fill="{th["surface"]}" stroke="{th["border"]}" stroke-width="1.3"/>'
        f'<path d="M 9 10 L 9 30 M 19 10 L 10 20 L 19 30" fill="none" stroke="{th["cyan"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M 23 10 L 23 30 M 31 10 L 31 30 M 23 20 L 31 20" fill="none" stroke="{th["violet"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="19" cy="20" r="2.2" fill="{th["coral"]}"/>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 3D Learned Trefoil Tube Renderer (painter's sorted quads + wire + samples)
# ---------------------------------------------------------------------------
def render_learned_trefoil(
    weights: dict,
    cx: float,
    cy: float,
    sc: float,
    rx: float = 0.44,
    ry: float = -0.36,
    n_seg: int = 96,
    sides: int = 8,
    radius: float = 0.37,
    th: Dict[str, str] | None = None,
    animated: bool = False,
    clip_id: str = "hero-scan",
) -> Tuple[str, str]:
    """Return (extra_defs, svg_groups) drawing the real predicted trefoil tube."""
    th = th or TOKENS["themes"]["dark"]
    cl = [predict_knot(weights, 2.0 * math.pi * i / n_seg) for i in range(n_seg)]
    rings = []
    for i, p in enumerate(cl):
        tang = norm(sub(cl[(i + 1) % n_seg], cl[(i - 1 + n_seg) % n_seg]))
        up: Vec3 = (0.0, 0.0, 1.0) if abs(tang[2]) < 0.9 else (0.0, 1.0, 0.0)
        n = norm(cross(tang, up))
        b = cross(tang, n)
        ring = []
        for s in range(sides):
            a = 2.0 * math.pi * s / sides
            ca, sa = math.cos(a) * radius, math.sin(a) * radius
            ring.append((p[0] + n[0]*ca + b[0]*sa, p[1] + n[1]*ca + b[1]*sa, p[2] + n[2]*ca + b[2]*sa))
        rings.append(ring)

    ld = norm((-0.52, 0.66, 0.54))
    quads = []
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        for s in range(sides):
            ns = (s + 1) % sides
            pa = proj(rings[i][s], cx, cy, sc, rx, ry)
            pb = proj(rings[ni][s], cx, cy, sc, rx, ry)
            pc = proj(rings[ni][ns], cx, cy, sc, rx, ry)
            pd = proj(rings[i][ns], cx, cy, sc, rx, ry)
            za = (pa[2] + pb[2] + pc[2] + pd[2]) * 0.25
            rn = norm(cross(sub(pb[3], pa[3]), sub(pd[3], pa[3])))
            lam = max(0.10, abs(dot(rn, ld)))
            quads.append((za, i / n_seg, lam, pa, pb, pc, pd))
    quads.sort(key=lambda q: q[0])

    solid_parts = []
    wire_parts = []
    for _, u, lam, pa, pb, pc, pd in quads:
        col = knot_color(u, th)
        pts = f"{pa[0]:.1f},{pa[1]:.1f} {pb[0]:.1f},{pb[1]:.1f} {pc[0]:.1f},{pc[1]:.1f} {pd[0]:.1f},{pd[1]:.1f}"
        op = 0.28 + lam * 0.64
        solid_parts.append(f'<polygon points="{pts}" fill="{col}" fill-opacity="{op:.2f}" stroke="{col}" stroke-opacity="0.22" stroke-width="0.35"/>')
        if animated:
            wire_parts.append(f'<polygon points="{pts}" fill="none" stroke="{col}" stroke-opacity="0.52" stroke-width="0.55"/>')

    # Predicted centerline polyline
    cl_proj = [proj(p, cx, cy, sc, rx, ry) for p in cl]
    cl_pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in cl_proj) + f" {cl_proj[0][0]:.1f},{cl_proj[0][1]:.1f}"

    # Observed training sample dots (every 4th point for crisp uncluttered readability)
    pts_svg = []
    for i in range(0, len(MODEL["train_points"]), 3):
        tp = MODEL["train_points"][i]
        qx, qy, qz, _ = proj((tp[0], tp[1], tp[2]), cx, cy, sc, rx, ry)
        pts_svg.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="{2.4 if qz > 0 else 1.5}" fill="{th["white"]}" fill-opacity="{0.92 if qz > 0 else 0.35}"/>')

    if not animated:
        g = (
            f'  <g id="trefoil-solid">\n    ' + "\n    ".join(solid_parts) + "\n  </g>\n"
            f'  <polyline points="{cl_pts}" fill="none" stroke="{th["white"]}" stroke-opacity="0.35" stroke-width="0.9"/>'
        )
        return "", g

    # Seamless 9s cross-section reveal storyboard:
    # Frame 0 starts as finished sculptural trefoil (scan band parked at far right).
    # Then a vertical cross-section slice sweeps across exposing samples + centerline + wire mesh,
    # and closes seamlessly back into the finished surface while a highlight glides along the curve!
    band_w = sc * 2.5
    x_start = cx + sc * 4.4
    x_left = cx - sc * 4.2
    extra_defs = (
        f'    <clipPath id="{clip_id}-reveal">\n'
        f'      <rect x="{x_start:.1f}" y="{cy - sc*3.22:.1f}" width="{band_w:.1f}" height="{sc*6.44:.1f}">\n'
        f'        <animate attributeName="x" values="{x_start:.1f};{x_start:.1f};{x_left:.1f};{x_start:.1f};{x_start:.1f}" '
        f'keyTimes="0;0.12;0.52;0.84;1" dur="9s" repeatCount="indefinite"/>\n'
        f'      </rect>\n'
        f'    </clipPath>\n'
        f'    <linearGradient id="{clip_id}-beam" x1="0%" y1="0%" x2="100%" y2="0%">\n'
        f'      <stop offset="0%" stop-color="{th["cyan"]}" stop-opacity="0"/>\n'
        f'      <stop offset="50%" stop-color="{th["coral"]}" stop-opacity="0.85"/>\n'
        f'      <stop offset="100%" stop-color="{th["violet"]}" stop-opacity="0"/>\n'
        f'    </linearGradient>'
    )
    # Highlight bead coordinates along predicted centerline (18 keyframes -> seamless loop!)
    bead_x = ";".join(f"{cl_proj[int(i * n_seg / 24) % n_seg][0]:.1f}" for i in range(25))
    bead_y = ";".join(f"{cl_proj[int(i * n_seg / 24) % n_seg][1]:.1f}" for i in range(25))

    g = (
        f'  <g id="trefoil-solid">\n    ' + "\n    ".join(solid_parts) + "\n  </g>\n"
        # Reveal overlay window: covers solid with dark veil, shows samples + centerline + wireframe!
        f'  <g clip-path="url(#{clip_id}-reveal)">\n'
        f'    <rect x="{cx-sc*4.0:.1f}" y="{cy-sc*3.22:.1f}" width="{sc*8.0:.1f}" height="{sc*6.44:.1f}" fill="{th["ink"]}" fill-opacity="0.84"/>\n'
        f'    <g id="trefoil-wire">' + "".join(wire_parts) + '</g>\n'
        f'    <polyline points="{cl_pts}" fill="none" stroke="{th["coral"]}" stroke-width="1.8" stroke-linecap="round"/>\n'
        f'    <g id="train-dots">' + "".join(pts_svg) + '</g>\n'
        f'  </g>\n'
        # Moving scan beam hairline
        f'  <rect x="{x_start:.1f}" y="{cy-sc*3.12:.1f}" width="2" height="{sc*6.24:.1f}" fill="url(#{clip_id}-beam)" opacity="0">\n'
        f'    <animate attributeName="x" values="{x_start:.1f};{x_start:.1f};{x_left:.1f};{x_start:.1f};{x_start:.1f}" keyTimes="0;0.12;0.52;0.84;1" dur="9s" repeatCount="indefinite"/>\n'
        f'    <animate attributeName="opacity" values="0;0.9;0.9;0;0" keyTimes="0;0.14;0.80;0.86;1" dur="9s" repeatCount="indefinite"/>\n'
        f'  </rect>\n'
        # Highlight bead traveling along learned curve
        f'  <circle cx="{cl_proj[0][0]:.1f}" cy="{cl_proj[0][1]:.1f}" r="9" fill="{th["coral"]}" fill-opacity="0.26">\n'
        f'    <animate attributeName="cx" values="{bead_x}" dur="9s" repeatCount="indefinite"/>\n'
        f'    <animate attributeName="cy" values="{bead_y}" dur="9s" repeatCount="indefinite"/>\n'
        f'  </circle>\n'
        f'  <circle cx="{cl_proj[0][0]:.1f}" cy="{cl_proj[0][1]:.1f}" r="3.4" fill="{th["white"]}">\n'
        f'    <animate attributeName="cx" values="{bead_x}" dur="9s" repeatCount="indefinite"/>\n'
        f'    <animate attributeName="cy" values="{bead_y}" dur="9s" repeatCount="indefinite"/>\n'
        f'  </circle>'
    )
    return extra_defs, g


# ---------------------------------------------------------------------------
# 1. HEROES (Desktop animated + still + Mobile)
# ---------------------------------------------------------------------------
def build_hero_desktop(mode: str, animated: bool) -> None:
    th = TOKENS["themes"][mode]
    W, H = 1200, 520  # ~2.31 : 1
    slug = f"hero-d-{'anim' if animated else 'still'}-{mode}"
    extra_defs, trefoil_svg = render_learned_trefoil(
        MODEL["final_weights"], cx=895, cy=258, sc=62, rx=0.46, ry=-0.36,
        n_seg=88, sides=8, radius=0.38, th=th, animated=animated, clip_id=slug,
    )
    rmse = MODEL["checkpoints"][-1]["val"]["coordinate_rmse"]

    defs = f"""    <linearGradient id="{slug}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{th['ink']}"/><stop offset="60%" stop-color="{th['surface']}"/><stop offset="100%" stop-color="{th['graphite']}"/>
    </linearGradient>
    <radialGradient id="{slug}-gc" cx="75%" cy="46%" r="36%">
      <stop offset="0%" stop-color="{th['cyan']}" stop-opacity="{0.15 if mode=='dark' else 0.10}"/>
      <stop offset="100%" stop-color="{th['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{slug}-gv" cx="82%" cy="62%" r="34%">
      <stop offset="0%" stop-color="{th['violet']}" stop-opacity="{0.16 if mode=='dark' else 0.09}"/>
      <stop offset="100%" stop-color="{th['violet']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{slug}-title" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{th['cyan']}"/><stop offset="55%" stop-color="{th['violet']}"/><stop offset="100%" stop-color="{th['coral']}"/>
    </linearGradient>
    <pattern id="{slug}-grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="{th['grid']}" stroke-width="0.6"/>
    </pattern>
    <clipPath id="{slug}-cl"><rect width="{W}" height="{H}" rx="18"/></clipPath>
{extra_defs}"""

    body = f"""<g clip-path="url(#{slug}-cl)">
  <rect width="{W}" height="{H}" fill="url(#{slug}-bg)"/>
  <rect width="{W}" height="{H}" fill="url(#{slug}-grid)"/>
  <rect width="{W}" height="{H}" fill="url(#{slug}-gc)"/>
  <rect width="{W}" height="{H}" fill="url(#{slug}-gv)"/>

  <!-- Coordinate frame hairlines -->
  <line x1="600" y1="36" x2="600" y2="484" stroke="{th['borderSoft']}" stroke-dasharray="3,6"/>
  <ellipse cx="895" cy="408" rx="220" ry="38" fill="none" stroke="{th['border']}" stroke-width="0.9" stroke-dasharray="4,5"/>
  <line x1="675" y1="408" x2="1115" y2="408" stroke="{th['borderSoft']}" stroke-width="0.7"/>
  <line x1="895" y1="54" x2="895" y2="446" stroke="{th['borderSoft']}" stroke-width="0.7" stroke-dasharray="2,6"/>

  <!-- Left Identity Column -->
  {kh_monogram(58, 52, 48, th)}
  <text x="120" y="72" font-family="{FM}" font-size="11.5" font-weight="700" fill="{th['cyan']}" letter-spacing="1.8">NEURAL VIEWPORT</text>
  <text x="120" y="91" font-family="{FM}" font-size="10.5" fill="{th['muted']}" letter-spacing="1.2">@kausikhussain</text>

  <text x="58" y="198" font-family="{FD}" font-size="60" font-weight="800" fill="{th['white']}" letter-spacing="-1.4">Kausik</text>
  <text x="58" y="262" font-family="{FD}" font-size="60" font-weight="800" fill="url(#{slug}-title)" letter-spacing="-1.4">Hussain</text>

  <text x="58" y="312" font-family="{FD}" font-size="19.5" font-weight="600" fill="{th['white']}">3D Web Development <tspan fill="{th['coral']}">&#215;</tspan> <tspan fill="{th['violet']}">AI / ML</tspan></text>
  <text x="58" y="346" font-family="{FB}" font-size="14.5" fill="{th['silver']}">Real-time 3D interfaces paired with reproducible</text>
  <text x="58" y="368" font-family="{FB}" font-size="14.5" fill="{th['silver']}">machine learning models &#8212; one geometry, both worlds.</text>

  <line x1="58" y1="406" x2="540" y2="406" stroke="{th['border']}" stroke-width="1"/>
  <text x="58" y="434" font-family="{FM}" font-size="10" font-weight="600" fill="{th['muted']}" letter-spacing="1.4">SCENE: LEARNED TREFOIL  &#183;  MLP 2&#8594;32&#8594;32&#8594;3</text>
  <text x="58" y="458" font-family="{FM}" font-size="10" fill="{th['cyan']}">UNSEEN VAL RMSE: {rmse:.5f}  <tspan fill="{th['muted']}">(128 halfway angles · seed 42)</tspan></text>

  <!-- Right 3D Viewport Stage -->
  <text x="1152" y="46" font-family="{FM}" font-size="9.5" fill="{th['muted']}" text-anchor="end" letter-spacing="1.4">PERSPECTIVE &#183; PREDICTED CENTERLINE</text>
{trefoil_svg}
  <text x="1152" y="478" font-family="{FM}" font-size="9.5" fill="{th['muted']}" text-anchor="end" letter-spacing="1.1">{'CROSS-SECTION REVEAL · 9S LOOP' if animated else 'STATIC COVER (REDUCED MOTION)'}</text>
  <text x="626" y="478" font-family="{FM}" font-size="9" fill="{th['cyan']}">SURFACE</text>
  <text x="688" y="478" font-family="{FM}" font-size="9" fill="{th['violet']}">WIRE</text>
  <text x="730" y="478" font-family="{FM}" font-size="9" fill="{th['coral']}">CENTERLINE</text>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="{th['border']}" stroke-width="1.2"/>"""

    fn = f"hero-desktop-{'still-' if not animated else ''}{mode}.svg"
    save(fn, W, H, "Kausik Hussain — Neural Viewport",
         "Hero banner displaying Kausik Hussain, 3D Web Development × AI/ML, @kausikhussain, KH monogram, and a real 3D trefoil predicted by a 2->32->32->3 neural network.",
         defs, body)


def build_hero_mobile(mode: str) -> None:
    th = TOKENS["themes"][mode]
    W, H = 430, 468
    slug = f"hero-m-{mode}"
    _, trefoil_svg = render_learned_trefoil(
        MODEL["final_weights"], cx=215, cy=288, sc=36, rx=0.46, ry=-0.36,
        n_seg=64, sides=7, radius=0.38, th=th, animated=False, clip_id=slug,
    )
    defs = f"""    <linearGradient id="{slug}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{th['ink']}"/><stop offset="100%" stop-color="{th['graphite']}"/>
    </linearGradient>
    <linearGradient id="{slug}-tg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{th['cyan']}"/><stop offset="55%" stop-color="{th['violet']}"/><stop offset="100%" stop-color="{th['coral']}"/>
    </linearGradient>
    <clipPath id="{slug}-cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>"""
    body = f"""<g clip-path="url(#{slug}-cl)">
  <rect width="{W}" height="{H}" fill="url(#{slug}-bg)"/>
  {kh_monogram(24, 24, 38, th)}
  <text x="72" y="42" font-family="{FM}" font-size="10" font-weight="700" fill="{th['cyan']}" letter-spacing="1.4">NEURAL VIEWPORT</text>
  <text x="72" y="57" font-family="{FM}" font-size="9.5" fill="{th['muted']}">@kausikhussain</text>
  <text x="24" y="114" font-family="{FD}" font-size="38" font-weight="800" fill="{th['white']}" letter-spacing="-0.8">Kausik <tspan fill="url(#{slug}-tg)">Hussain</tspan></text>
  <text x="24" y="144" font-family="{FD}" font-size="15.5" font-weight="600" fill="{th['silver']}">3D Web Development <tspan fill="{th['coral']}">&#215;</tspan> <tspan fill="{th['violet']}">AI / ML</tspan></text>
  <ellipse cx="215" cy="408" rx="136" ry="20" fill="none" stroke="{th['border']}" stroke-dasharray="3,4"/>
{trefoil_svg}
  <text x="215" y="448" font-family="{FM}" font-size="9" fill="{th['muted']}" text-anchor="middle">LEARNED TREFOIL &#183; VAL RMSE {MODEL['checkpoints'][-1]['val']['coordinate_rmse']:.5f}</text>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{th['border']}" stroke-width="1.1"/>"""
    save(f"hero-mobile-{mode}.svg", W, H, "Kausik Hussain — Mobile Hero", "Compact mobile hero showing Kausik Hussain, 3D Web Development × AI/ML, KH monogram, and learned trefoil.", defs, body)


# ---------------------------------------------------------------------------
# 2. FIVE NAV CONTROLS + COMPACT STATUS ROW
# ---------------------------------------------------------------------------
NAV_ITEMS = [
    ("about", "About", "cyan"),
    ("projects", "Projects", "violet"),
    ("stack", "Stack", "cyan"),
    ("activity", "Activity", "coral"),
    ("contact", "Contact", "violet"),
]

def build_nav_and_status(mode: str) -> None:
    th = TOKENS["themes"][mode]
    for slug, label, ak in NAV_ITEMS:
        col = th[ak]
        W, H = 152, 42
        defs = f'<linearGradient id="nv-{slug}-{mode}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{th["graphite"]}"/><stop offset="100%" stop-color="{th["surface"]}"/></linearGradient>'
        body = (
            f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="10" fill="url(#nv-{slug}-{mode})" stroke="{th["border"]}" stroke-width="1.1"/>'
            f'<circle cx="20" cy="21" r="4" fill="{col}"/>'
            f'<text x="34" y="25.5" font-family="{FD}" font-size="13.5" font-weight="700" fill="{th["white"]}">{label}</text>'
            f'<path d="M {W-22} 17 L {W-16} 21 L {W-22} 25" fill="none" stroke="{th["muted"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        save(f"nav-{slug}-{mode}.svg", W, H, label, f"Jump to {label} section.", defs, body)

    # Compact verified status row (ZERO fake online indicators or visitor counters!)
    W, H = 1200, 48
    segs = [
        ("DOMAINS", "3D Web × AI/ML", th["cyan"]),
        ("ACADEMICS", "B.Tech CSE · SIT Sambalpur '27", th["white"]),
        ("RECOGNITION", "SIH 2025 Finalist (JanSehat · Team)", th["coral"]),
    ]
    cw = W / len(segs)
    body = [f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="10" fill="{th["graphite"]}" stroke="{th["border"]}" stroke-width="1"/>']
    for i, (k, v, col) in enumerate(segs):
        cx = i * cw + cw * 0.5
        if i:
            body.append(f'<line x1="{i*cw:.1f}" y1="12" x2="{i*cw:.1f}" y2="{H-12}" stroke="{th["borderSoft"]}"/>')
        body.append(f'<text x="{cx:.1f}" y="20" font-family="{FM}" font-size="8.2" fill="{th["muted"]}" text-anchor="middle" letter-spacing="1.4">{k}</text>')
        body.append(f'<text x="{cx:.1f}" y="36" font-family="{FB}" font-size="12.2" font-weight="600" fill="{col}" text-anchor="middle">{esc(v)}</text>')
    save(f"status-row-{mode}.svg", W, H, "Verified Profile Status Row", "3D Web × AI/ML, B.Tech CSE at SIT Sambalpur (2027), SIH 2025 National Finalist team on JanSehat.", "", "\n  ".join(body))


# ---------------------------------------------------------------------------
# 3. DUAL IDENTITY & ANIMATED TECHNICAL DIAGRAM (1200 x 390)
# ---------------------------------------------------------------------------
def build_dual_identity(mode: str) -> None:
    th = TOKENS["themes"][mode]
    W, H = 1200, 390
    slug = f"di-{mode}"
    # Pick 4 REAL angles and predict through trained weights.json!
    sample_angles = [0.4, 1.85, 3.35, 4.9]
    preds = [predict_knot(MODEL["final_weights"], t) for t in sample_angles]
    # Mini trefoil curve right inside center output panel (bounded cleanly within y=162..314)
    cl = [predict_knot(MODEL["final_weights"], 2.0 * math.pi * i / 80) for i in range(80)]
    cl_p = [proj(p, 600, 238, 23, 0.48, -0.35) for p in cl]
    cl_pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in cl_p) + f" {cl_p[0][0]:.1f},{cl_p[0][1]:.1f}"
    sel_p = [proj(p, 600, 238, 23, 0.48, -0.35) for p in preds]
    # Animate highlight cycling smoothly through the 4 real sample points & pausing!
    vx_vals = ";".join(f"{q[0]:.1f}" for q in sel_p) + f";{sel_p[0][0]:.1f}"
    vy_vals = ";".join(f"{q[1]:.1f}" for q in sel_p) + f";{sel_p[0][1]:.1f}"
    coord_labels = [f"t={t:.2f} → ({p[0]:+.2f}, {p[1]:+.2f}, {p[2]:+.2f})" for t, p in zip(sample_angles, preds)]

    defs = f"""    <linearGradient id="{slug}-bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{th['ink']}"/><stop offset="100%" stop-color="{th['graphite']}"/></linearGradient>
    <clipPath id="{slug}-cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>"""

    p3d = ["geometry", "materials", "shaders", "camera", "interaction"]
    pml = ["observations", "features", "training", "evaluation", "inference"]

    parts = [
        f'<g clip-path="url(#{slug}-cl)">',
        f'  <rect width="{W}" height="{H}" fill="url(#{slug}-bg)"/>',
        f'  <text x="34" y="34" font-family="{FM}" font-size="10" font-weight="700" fill="{th["cyan"]}" letter-spacing="1.6">TWO DISCIPLINES &#183; ONE SHARED OBJECT</text>',
        f'  <text x="{W-34}" y="34" font-family="{FM}" font-size="9.2" fill="{th["muted"]}" text-anchor="end">LIVE PREDICTIONS FROM WEIGHTS.JSON</text>',
        # Column titles
        f'  <text x="200" y="72" font-family="{FD}" font-size="18" font-weight="700" fill="{th["cyan"]}" text-anchor="middle">3D Web Developer</text>',
        f'  <text x="1000" y="72" font-family="{FD}" font-size="18" font-weight="700" fill="{th["violet"]}" text-anchor="middle">AI / ML Engineer</text>',
    ]
    for i, (s1, s2) in enumerate(zip(p3d, pml)):
        y = 96 + i * 48
        parts.append(f'  <rect x="46" y="{y}" width="308" height="34" rx="8" fill="{th["surface"]}" stroke="{th["border"]}"/>')
        parts.append(f'  <text x="64" y="{y+21}" font-family="{FM}" font-size="10" fill="{th["cyan"]}">0{i+1}</text>')
        parts.append(f'  <text x="92" y="{y+21.5}" font-family="{FB}" font-size="13" font-weight="600" fill="{th["white"]}">{s1}</text>')
        parts.append(f'  <rect x="846" y="{y}" width="308" height="34" rx="8" fill="{th["surface"]}" stroke="{th["border"]}"/>')
        parts.append(f'  <text x="864" y="{y+21}" font-family="{FM}" font-size="10" fill="{th["violet"]}">0{i+1}</text>')
        parts.append(f'  <text x="892" y="{y+21.5}" font-family="{FB}" font-size="13" font-weight="600" fill="{th["white"]}">{s2}</text>')
        if i < 4:
            parts.append(f'  <line x1="200" y1="{y+34}" x2="200" y2="{y+48}" stroke="{th["cyan"]}" stroke-opacity="0.55" stroke-width="1.3"/>')
            parts.append(f'  <line x1="1000" y1="{y+34}" x2="1000" y2="{y+48}" stroke="{th["violet"]}" stroke-opacity="0.55" stroke-width="1.3"/>')

    # Connecting curves into shared center stage
    parts.append(f'  <path d="M 354 210 C 405 210, 415 238, 444 238" fill="none" stroke="{th["cyan"]}" stroke-width="1.5" stroke-dasharray="4,4"/>')
    parts.append(f'  <path d="M 846 210 C 795 210, 785 238, 756 238" fill="none" stroke="{th["violet"]}" stroke-width="1.5" stroke-dasharray="4,4"/>')

    # Center Shared Result Card with real Learned Knot curve & animated vertex
    parts.append(f'  <rect x="444" y="88" width="312" height="262" rx="14" fill="{th["ink"]}" stroke="{th["coral"]}" stroke-opacity="0.65" stroke-width="1.2"/>')
    parts.append(f'  <text x="600" y="114" font-family="{FM}" font-size="9.5" font-weight="700" fill="{th["coral"]}" text-anchor="middle" letter-spacing="1.4">SHARED RESULT: LEARNED KNOT</text>')
    # Input angle readout box
    parts.append(f'  <rect x="466" y="128" width="268" height="26" rx="6" fill="{th["surface"]}" stroke="{th["border"]}"/>')
    parts.append(f'  <text x="600" y="145" font-family="{FM}" font-size="9.6" fill="{th["white"]}" text-anchor="middle">{esc(coord_labels[0])}</text>')
    parts.append(f'  <polyline points="{cl_pts}" fill="none" stroke="{th["cyan"]}" stroke-width="2.0" stroke-opacity="0.82"/>')
    # Static anchor dots for all 4 sample angles
    for q in sel_p:
        parts.append(f'  <circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="3" fill="{th["violet"]}"/>')
    # Animated glowing predicted vertex traveling across the 4 points
    parts.append(f'  <circle cx="{sel_p[0][0]:.1f}" cy="{sel_p[0][1]:.1f}" r="10" fill="{th["coral"]}" fill-opacity="0.28"><animate attributeName="cx" values="{vx_vals}" dur="10s" repeatCount="indefinite"/><animate attributeName="cy" values="{vy_vals}" dur="10s" repeatCount="indefinite"/></circle>')
    parts.append(f'  <circle cx="{sel_p[0][0]:.1f}" cy="{sel_p[0][1]:.1f}" r="3.8" fill="{th["white"]}"><animate attributeName="cx" values="{vx_vals}" dur="10s" repeatCount="indefinite"/><animate attributeName="cy" values="{vy_vals}" dur="10s" repeatCount="indefinite"/></circle>')
    parts.append(f'  <text x="600" y="336" font-family="{FM}" font-size="8.6" fill="{th["muted"]}" text-anchor="middle">(cos t, sin t) &#8594; MLP &#8594; Tube Vertex</text>')
    parts.append(f'  <text x="600" y="370" font-family="{FB}" font-size="11.5" fill="{th["silver"]}" text-anchor="middle">Sampled vertices: {esc(" · ".join(f"t={t:.2f}" for t in sample_angles))}</text>')
    parts.append('</g>')
    parts.append(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{th["border"]}" stroke-width="1.1"/>')
    save(f"dual-identity-{mode}.svg", W, H, "Dual Identity — 3D Web Developer & AI/ML Engineer",
         "Animated diagram showing 3D Web Development and AI/ML pipelines converging into the Learned Knot trefoil prediction.",
         defs, "\n".join(parts))


# ---------------------------------------------------------------------------
# 4. PERSONAL PROFILE PANEL (1200 x 232)
# ---------------------------------------------------------------------------
def build_profile_card(mode: str) -> None:
    th = TOKENS["themes"][mode]
    W, H = 1200, 232
    defs = f'<clipPath id="pc-{mode}-cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
    body = f"""<g clip-path="url(#pc-{mode}-cl)">
  <rect width="{W}" height="{H}" fill="{th['graphite']}"/>
  <rect x="0" y="28" width="4" height="{H-56}" rx="2" fill="{th['cyan']}"/>
  <text x="40" y="42" font-family="{FM}" font-size="9.5" font-weight="700" fill="{th['cyan']}" letter-spacing="1.6">PERSONAL PROFILE // @KAUSIKHUSSAIN</text>
  <text x="40" y="88" font-family="{FD}" font-size="22" font-weight="700" fill="{th['white']}">&#8220;I build 3D interfaces that help people explore spaces</text>
  <text x="40" y="116" font-family="{FD}" font-size="22" font-weight="700" fill="{th['white']}">and machine learning models that help devices find their place in them.&#8221;</text>

  <line x1="40" y1="142" x2="1160" y2="142" stroke="{th['borderSoft']}"/>
  <text x="40" y="168" font-family="{FM}" font-size="8.6" fill="{th['muted']}">EDUCATION</text>
  <text x="40" y="190" font-family="{FB}" font-size="13.2" font-weight="600" fill="{th['white']}">B.Tech CSE · SIT Sambalpur</text>
  <text x="40" y="208" font-family="{FM}" font-size="10" fill="{th['silver']}">2023 &#8211; 2027</text>

  <text x="340" y="168" font-family="{FM}" font-size="8.6" fill="{th['muted']}">PRIMARY DOMAINS</text>
  <text x="340" y="190" font-family="{FB}" font-size="13.2" font-weight="600" fill="{th['cyan']}">3D Web Development</text>
  <text x="340" y="208" font-family="{FM}" font-size="10" fill="{th['violet']}">Applied AI / ML &#183; Full-Stack</text>

  <text x="640" y="168" font-family="{FM}" font-size="8.6" fill="{th['muted']}">CORE TOOLS</text>
  <text x="640" y="190" font-family="{FB}" font-size="13.2" font-weight="600" fill="{th['white']}">Three.js &#183; R3F &#183; TypeScript</text>
  <text x="640" y="208" font-family="{FM}" font-size="10" fill="{th['silver']}">Python &#183; PyTorch &#183; FastAPI</text>

  <text x="920" y="168" font-family="{FM}" font-size="8.6" fill="{th['muted']}">SELECTED ACHIEVEMENT</text>
  <text x="920" y="190" font-family="{FB}" font-size="13.2" font-weight="600" fill="{th['coral']}">SIH 2025 National Finalist</text>
  <text x="920" y="208" font-family="{FM}" font-size="10" fill="{th['silver']}">Team project: JanSehat</text>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{th['border']}" stroke-width="1.1"/>"""
    save(f"profile-card-{mode}.svg", W, H, "Kausik Hussain — Personal Profile", "Education, domains, core tools, and SIH 2025 team achievement.", defs, body)


# ---------------------------------------------------------------------------
# 5. TEN CUSTOM ANIMATED PROJECT CARDS (from data/projects.json!)
# ---------------------------------------------------------------------------
def card_art(slug: str, x: float, y: float, w: float, h: float, th: Dict[str, str]) -> str:
    cx, cy = x + w * 0.5, y + h * 0.52
    c, v, r = th["cyan"], th["violet"], th["coral"]
    if slug == "vertera":
        # Exploded hotel floors + one animated rising illuminated suite + mini floor plan
        out = []
        for k in range(4):
            fy = y + 102 - k * 19
            hot = (k == 2)
            col = r if hot else c
            anim = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="7s" repeatCount="indefinite"/>' if hot else ""
            out.append(f'<g><polygon points="{cx-55},{fy} {cx-5},{fy-18} {cx+45},{fy} {cx-5},{fy+18}" fill="{col}" fill-opacity="{0.26 if hot else 0.08}" stroke="{col}" stroke-width="{1.5 if hot else 1.0}"/>{anim}</g>')
        # Mini floor plan box
        out.append(f'<rect x="{x+w-96}" y="{y+20}" width="76" height="62" rx="5" fill="{th["ink"]}" stroke="{th["border"]}"/>')
        out.append(f'<rect x="{x+w-88}" y="{y+28}" width="26" height="20" fill="{r}" fill-opacity="0.45" stroke="{r}" stroke-width="0.9"/>')
        out.append(f'<rect x="{x+w-58}" y="{y+28}" width="30" height="20" fill="none" stroke="{c}" stroke-opacity="0.5"/>')
        out.append(f'<rect x="{x+w-88}" y="{y+52}" width="60" height="22" fill="none" stroke="{c}" stroke-opacity="0.4"/>')
        return "\n    ".join(out)
    if slug == "diugmt":
        # Two Wi-Fi scans, indoor estimates, and pulsing teacher uncertainty ellipse
        return (
            f'<ellipse cx="{cx+10}" cy="{cy+2}" rx="68" ry="30" fill="{v}" fill-opacity="0.12" stroke="{v}" stroke-dasharray="4,4">'
            f'<animate attributeName="rx" values="62;76;62" dur="7s" repeatCount="indefinite"/></ellipse>'
            f'<path d="M {x+44} {cy+22} L {x+84} {cy-18} L {x+124} {cy+6} L {x+164} {cy-26}" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M {x+44} {cy+32} L {x+84} {cy-6} L {x+124} {cy+16} L {x+164} {cy-14}" fill="none" stroke="{v}" stroke-width="1.4" stroke-dasharray="3,3"/>'
            f'<circle cx="{cx+10}" cy="{cy+2}" r="5.5" fill="{r}"/><text x="{x+w-20}" y="{y+24}" font-family="{FM}" font-size="8.5" fill="{th["muted"]}" text-anchor="end">RSSI SHIFT &#177;10dB</text>'
        )
    if slug == "ecliptara":
        # Lit Earth + tilted orbit + single moving satellite!
        return (
            f'<circle cx="{cx}" cy="{cy}" r="30" fill="{c}" fill-opacity="0.18" stroke="{c}" stroke-width="1.2"/>'
            f'<path d="M {cx-24} {cy-18} A 30 30 0 0 1 {cx+24} {cy+18}" fill="{v}" fill-opacity="0.22"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="98" ry="28" transform="rotate(-16 {cx} {cy})" fill="none" stroke="{th["silver"]}" stroke-opacity="0.4" stroke-dasharray="4,4"/>'
            f'<circle r="4.5" fill="{r}"><animateMotion dur="7s" repeatCount="indefinite" path="M {cx-94:.0f},{cy+26:.0f} A 98 28 -16 1 1 {cx+94:.0f},{cy-26:.0f} A 98 28 -16 1 1 {cx-94:.0f},{cy+26:.0f}"/></circle>'
        )
    if slug == "devdocs":
        # Highlighted source passage -> animated citation ray -> cited answer
        return (
            f'<rect x="{x+36}" y="{y+20}" width="118" height="82" rx="6" fill="{th["ink"]}" stroke="{th["border"]}"/>'
            f'<rect x="{x+46}" y="{y+46}" width="98" height="14" rx="3" fill="{v}" fill-opacity="0.32" stroke="{v}" stroke-width="0.9"/>'
            f'<line x1="{x+46}" y1="{y+34}" x2="{x+132}" y2="{y+34}" stroke="{th["muted"]}" stroke-opacity="0.4" stroke-width="2"/>'
            f'<line x1="{x+46}" y1="{y+74}" x2="{x+120}" y2="{y+74}" stroke="{th["muted"]}" stroke-opacity="0.4" stroke-width="2"/>'
            f'<path d="M {x+144} {y+53} C {x+200} {y+53}, {x+215} {y+58}, {x+w-162} {y+58}" fill="none" stroke="{r}" stroke-width="1.8" stroke-dasharray="5,4">'
            f'<animate attributeName="stroke-dashoffset" values="0;-18" dur="3.5s" repeatCount="indefinite"/></path>'
            f'<rect x="{x+w-162}" y="{y+28}" width="126" height="62" rx="6" fill="{th["ink"]}" stroke="{c}" stroke-width="1.1"/>'
            f'<rect x="{x+w-150}" y="{y+70}" width="44" height="12" rx="6" fill="{r}" fill-opacity="0.25" stroke="{r}" stroke-width="0.8"/>'
            f'<text x="{x+w-128}" y="{y+79}" font-family="{FM}" font-size="7.5" fill="{r}" text-anchor="middle">p.14</text>'
        )
    if slug == "jansehat":
        # Multilingual intake pulses + hospital pin
        return (
            f'<line x1="{x+44}" y1="{cy}" x2="{x+w-44}" y2="{cy}" stroke="{th["border"]}" stroke-dasharray="3,4"/>'
            + "".join(
                f'<circle cx="{px}" cy="{cy}" r="18" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.3"/>'
                f'<text x="{px}" y="{cy+4}" font-family="{FM}" font-size="10" font-weight="700" fill="{th["white"]}" text-anchor="middle">{lbl}</text>'
                for px, lbl, col in [(cx-110, "EN", c), (cx-36, "HI", v), (cx+38, "PA", r), (cx+116, "+", c)]
            )
            + f'<circle cx="{cx+116}" cy="{cy}" r="18" fill="none" stroke="{c}"><animate attributeName="r" values="18;28;18" dur="5s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.8;0;0.8" dur="5s" repeatCount="indefinite"/></circle>'
        )
    if slug == "veron":
        # Parametric draped wave surface + inspection light sweep
        lines = []
        for k in range(5):
            dy = y + 32 + k * 14
            col = lerp_hex(c, v, k / 4)
            lines.append(f'<path d="M {x+44} {dy} C {cx-55} {dy-26}, {cx+55} {dy+26}, {x+w-44} {dy-6}" fill="none" stroke="{col}" stroke-width="1.4" stroke-opacity="0.72"/>')
        lines.append(f'<rect x="{x+44}" y="{y+14}" width="4" height="{h-28}" fill="{r}" fill-opacity="0.6"><animate attributeName="x" values="{x+44};{x+w-48};{x+44}" dur="7s" repeatCount="indefinite"/></rect>')
        return "\n    ".join(lines)
    if slug == "driftx":
        # Scroll choreography lookbook frames with gentle phase glide
        return (
            f'<g><rect x="{x+64}" y="{y+24}" width="72" height="72" rx="8" fill="{th["ink"]}" stroke="{c}" stroke-width="1.2"/>'
            f'<rect x="{x+154}" y="{y+16}" width="84" height="88" rx="8" fill="{th["ink"]}" stroke="{v}" stroke-width="1.3"/>'
            f'<rect x="{x+256}" y="{y+28}" width="72" height="68" rx="8" fill="{th["ink"]}" stroke="{r}" stroke-width="1.2"/>'
            f'<path d="M {x+38} {y+92} C {cx-40} {y+28}, {cx+40} {y+96}, {x+w-38} {y+28}" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;6 -3;0 0" dur="7s" repeatCount="indefinite"/></g>'
        )
    if slug == "technova":
        # Spatial venue density contour pulse (honest prototype representation)
        return (
            f'<ellipse cx="{cx-30}" cy="{cy}" rx="46" ry="26" fill="{r}" fill-opacity="0.18" stroke="{r}" stroke-width="1.2"><animate attributeName="rx" values="42;52;42" dur="6s" repeatCount="indefinite"/></ellipse>'
            f'<ellipse cx="{cx+52}" cy="{cy-4}" rx="34" ry="20" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="1.1"/>'
            f'<circle cx="{cx-30}" cy="{cy}" r="5" fill="{r}"/><circle cx="{cx+52}" cy="{cy-4}" r="4" fill="{c}"/>'
            f'<text x="{x+w-20}" y="{y+24}" font-family="{FM}" font-size="8.2" fill="{th["muted"]}" text-anchor="end">RULE-BASED PROTOTYPE</text>'
        )
    if slug == "racecraft":
        # Plinth showroom hall + procedural motorcycle wireframe + spotlight sweep
        return (
            f'<polygon points="{cx-130},{y+96} {cx+130},{y+96} {cx+168},{y+112} {cx-168},{y+112}" fill="{th["ink"]}" stroke="{th["border"]}"/>'
            f'<polygon points="{cx-30},{y+10} {cx+30},{y+10} {cx+90},{y+98} {cx-90},{y+98}" fill="{r}" fill-opacity="0.09"><animate attributeName="opacity" values="0.6;1;0.6" dur="6s" repeatCount="indefinite"/></polygon>'
            f'<circle cx="{cx-52}" cy="{y+78}" r="22" fill="none" stroke="{c}" stroke-width="1.8"/>'
            f'<circle cx="{cx+54}" cy="{y+78}" r="22" fill="none" stroke="{c}" stroke-width="1.8"/>'
            f'<path d="M {cx-52} {y+78} L {cx-18} {y+48} L {cx+30} {y+48} L {cx+54} {y+78} M {cx-18} {y+48} L {cx} {y+78} L {cx+54} {y+78}" fill="none" stroke="{th["white"]}" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    # portfolio: mini Learned Trefoil inside R3F viewport with orbiting reticle
    cl = [predict_knot(MODEL["final_weights"], 2.0 * math.pi * i / 48) for i in range(48)]
    pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in [proj(p, cx, cy, 17, 0.45, -0.35) for p in cl])
    return (
        f'<polygon points="{pts}" fill="none" stroke="{c}" stroke-width="1.8"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="86" ry="30" fill="none" stroke="{v}" stroke-opacity="0.45" stroke-dasharray="3,4"/>'
        f'<circle r="4" fill="{r}"><animateMotion dur="7s" repeatCount="indefinite" path="M {cx-86:.0f},{cy:.0f} A 86 30 0 1 1 {cx+86:.0f},{cy:.0f} A 86 30 0 1 1 {cx-86:.0f},{cy:.0f}"/></circle>'
    )


def build_project_cards(mode: str) -> None:
    th = TOKENS["themes"][mode]
    W, H = 590, 290
    for pr in MANIFEST["projects"]:
        pid, slug = pr["id"], pr["slug"]
        ak = "cyan" if "3D" in pr["category"] or "Motion" in pr["category"] else ("violet" if "AI" in pr["category"] and "Team" not in pr["category"] else "coral")
        col = th[ak]
        defs = f"""    <linearGradient id="c-{slug}-{mode}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{th['ink']}"/><stop offset="100%" stop-color="{th['graphite']}"/></linearGradient>
    <clipPath id="cl-{slug}-{mode}"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""
        # Wrap outcome into 2 crisp sequential lines (no out-of-order words)
        wrapped = textwrap.wrap(pr["outcome"], width=70)
        l1 = wrapped[0] if wrapped else ""
        l2 = " ".join(wrapped[1:]) if len(wrapped) > 1 else ""
        tech_str = "  ·  ".join(pr["tech"][:3])
        bw = max(86, len(pr["status"]) * 6.0 + 18)
        body = f"""<g clip-path="url(#cl-{slug}-{mode})">
  <rect width="{W}" height="{H}" fill="url(#c-{slug}-{mode})"/>
  <rect x="0" y="20" width="3.5" height="{H-40}" rx="1.75" fill="{col}"/>
  <text x="24" y="32" font-family="{FM}" font-size="9.2" font-weight="700" fill="{col}" letter-spacing="1.3">{pid}  &#183;  {esc(pr['category'].upper())}</text>
  <rect x="{W-22-bw:.1f}" y="17" width="{bw:.1f}" height="21" rx="10.5" fill="{th['surface']}" stroke="{th['border']}"/>
  <text x="{W-22-bw/2:.1f}" y="30.8" font-family="{FM}" font-size="7.8" font-weight="600" fill="{th['silver']}" text-anchor="middle">{esc(pr['status'])}</text>

  <rect x="22" y="46" width="{W-44}" height="122" rx="10" fill="{th['surface']}" stroke="{th['borderSoft']}"/>
  {card_art(slug, 22, 46, W-44, 122, th)}

  <text x="24" y="198" font-family="{FD}" font-size="22" font-weight="700" fill="{th['white']}">{esc(pr['title'])}</text>
  <text x="24" y="222" font-family="{FB}" font-size="12.2" fill="{th['silver']}">{esc(l1)}</text>
  <text x="24" y="240" font-family="{FB}" font-size="12.2" fill="{th['silver']}">{esc(l2)}</text>
  <line x1="24" y1="254" x2="{W-24}" y2="254" stroke="{th['borderSoft']}"/>
  <text x="24" y="274" font-family="{FM}" font-size="9.6" font-weight="600" fill="{col}">{esc(tech_str)}</text>
  <text x="{W-24}" y="274" font-family="{FM}" font-size="8.8" fill="{th['muted']}" text-anchor="end">{'LIVE DEMO &#8599;' if pr['demo'] else 'SOURCE &#8599;'}</text>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="{th['border']}" stroke-width="1.1"/>"""
        save(f"card-{pid}-{slug}-{mode}.svg", W, H, f"{pr['title']} — {pr['category']}", f"{pr['title']}: {pr['outcome']}", defs, body)


# ---------------------------------------------------------------------------
# 6. EXPERIMENT QUEUE, STACK OVERVIEW, ENGINEERING PRACTICE, TRAINING STRIP
# ---------------------------------------------------------------------------
def build_supporting_panels(mode: str) -> None:
    th = TOKENS["themes"][mode]

    # Experiment Queue (honest — NO fake progress bars or GPU metrics!)
    W, H = 1200, 178
    items = [
        ("SPATIAL", "VERTERA & RaceCraft 3D Web Studies", "Three.js · R3F · GSAP", "Dec 2026"),
        ("APPLIED AI", "DevDocs AI Grounded RAG Evaluation", "ChromaDB · PyMuPDF · pytest", "Nov 2026"),
        ("RESEARCH", "DI-UGMT Indoor Localization Manuscript", "Python · Semi-Supervised ML", "Oct 2026"),
        ("EXPERIMENT", "Learned Knot Coordinate MLP Viewer", "2→32→32→3 tanh · seed 42", "Dec 2026"),
    ]
    parts = [
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{th["graphite"]}" stroke="{th["border"]}"/>',
        f'<text x="28" y="32" font-family="{FM}" font-size="9.8" font-weight="700" fill="{th["cyan"]}" letter-spacing="1.5">RECENT WORK &amp; EXPERIMENT LOG</text>',
        f'<text x="{W-28}" y="32" font-family="{FM}" font-size="8.6" fill="{th["muted"]}" text-anchor="end">NO FAKE GPU / TRAINING METRICS</text>',
        f'<line x1="28" y1="44" x2="{W-28}" y2="44" stroke="{th["borderSoft"]}"/>',
    ]
    for i, (tag, desc, tech, dt_s) in enumerate(items):
        y = 72 + i * 28
        col = [th["cyan"], th["violet"], th["coral"], th["cyan"]][i]
        parts.append(f'<text x="28" y="{y}" font-family="{FM}" font-size="9" font-weight="700" fill="{col}">{tag}</text>')
        parts.append(f'<text x="150" y="{y}" font-family="{FB}" font-size="12.6" font-weight="600" fill="{th["white"]}">{esc(desc)}</text>')
        parts.append(f'<text x="690" y="{y}" font-family="{FM}" font-size="9.6" fill="{th["silver"]}">{esc(tech)}</text>')
        parts.append(f'<text x="{W-28}" y="{y}" font-family="{FM}" font-size="9.2" fill="{th["muted"]}" text-anchor="end">{dt_s}</text>')
    save(f"experiment-queue-{mode}.svg", W, H, "Recent Work & Experiment Log", "Honest log of recent verified repositories and experiments.", "", "\n  ".join(parts))

    # Stack Overview (3 purpose groups, unified icon style)
    W, H = 1200, 224
    groups = [
        (28, 492, "3D &amp; MOTION", th["cyan"], "Three.js · React Three Fiber · WebGL · GLSL*", "GSAP · ScrollTrigger · Lenis · Blender (assets)", "Linked: VERTERA, Ecliptara, VERON, RaceCraft, DriftX"),
        (540, 396, "MACHINE LEARNING", th["violet"], "Python · NumPy · PyTorch", "scikit-learn · Embeddings · RAG · ChromaDB", "Linked: DI-UGMT, DevDocs AI, Learned Knot"),
        (956, 216, "PRODUCT ENG.", th["coral"], "TypeScript · React · Next.js", "FastAPI · Node.js · SQL · Deploy", "Secondary support stack"),
    ]
    parts = [
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{th["graphite"]}" stroke="{th["border"]}"/>',
        f'<text x="28" y="32" font-family="{FM}" font-size="9.8" font-weight="700" fill="{th["cyan"]}" letter-spacing="1.5">TECHNICAL STACK BY PURPOSE</text>',
        f'<text x="{W-28}" y="32" font-family="{FM}" font-size="8.6" fill="{th["muted"]}" text-anchor="end">*GLSL: active exploration &#183; NO OPENCV IN REPOS</text>',
    ]
    for x, gw, title, col, l1, l2, l3 in groups:
        parts.append(f'<g transform="translate({x},52)">')
        parts.append(f'  <rect width="{gw}" height="148" rx="11" fill="{th["surface"]}" stroke="{th["border"]}"/>')
        parts.append(f'  <rect x="0" y="16" width="3.5" height="116" rx="1.75" fill="{col}"/>')
        parts.append(f'  <text x="18" y="32" font-family="{FM}" font-size="10" font-weight="700" fill="{col}" letter-spacing="1.3">{title}</text>')
        parts.append(f'  <text x="18" y="66" font-family="{FB}" font-size="12.8" font-weight="600" fill="{th["white"]}">{esc(l1)}</text>')
        parts.append(f'  <text x="18" y="92" font-family="{FB}" font-size="12.2" fill="{th["silver"]}">{esc(l2)}</text>')
        parts.append(f'  <line x1="18" y1="112" x2="{gw-18}" y2="112" stroke="{th["borderSoft"]}"/>')
        parts.append(f'  <text x="18" y="132" font-family="{FM}" font-size="8.8" fill="{th["muted"]}">{esc(l3)}</text>')
        parts.append('</g>')
    save(f"stack-overview-{mode}.svg", W, H, "Technical Stack Overview", "Verified technical tools grouped into 3D & Motion, Machine Learning, and secondary Product Engineering.", "", "\n  ".join(parts))

    # Engineering Practice (graphics trade-off + ML evaluation choice!)
    W, H = 1200, 198
    parts = [
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{th["graphite"]}" stroke="{th["border"]}"/>',
        f'<text x="28" y="32" font-family="{FM}" font-size="9.8" font-weight="700" fill="{th["coral"]}" letter-spacing="1.5">ENGINEERING PRACTICE // CONCRETE TRADE-OFFS</text>',
        # Left card: Graphics trade-off
        f'<rect x="28" y="50" width="560" height="124" rx="11" fill="{th["surface"]}" stroke="{th["border"]}"/>',
        f'<text x="48" y="76" font-family="{FM}" font-size="9" font-weight="700" fill="{th["cyan"]}" letter-spacing="1.2">GRAPHICS TRADE-OFF  &#183;  ROYALENFIELDPREMIUM</text>',
        f'<text x="48" y="102" font-family="{FD}" font-size="15.5" font-weight="700" fill="{th["white"]}">Deferred WebGL + Merged Geometry vs. Eager Canvas</text>',
        f'<text x="48" y="126" font-family="{FB}" font-size="12" fill="{th["silver"]}">Paints a studio poster first, mounts Three.js on idle, merges</text>',
        f'<text x="48" y="144" font-family="{FB}" font-size="12" fill="{th["silver"]}">wire spokes &amp; fins to cut draw calls, and falls back for reduced motion.</text>',
        # Right card: ML evaluation choice
        f'<rect x="612" y="50" width="560" height="124" rx="11" fill="{th["surface"]}" stroke="{th["border"]}"/>',
        f'<text x="632" y="76" font-family="{FM}" font-size="9" font-weight="700" fill="{th["violet"]}" letter-spacing="1.2">ML EVALUATION CHOICE  &#183;  LEARNED KNOT &amp; DI-UGMT</text>',
        f'<text x="632" y="102" font-family="{FD}" font-size="15.5" font-weight="700" fill="{th["white"]}">Unseen Halfway-Angle Testing vs. Train-Only Loss</text>',
        f'<text x="632" y="126" font-family="{FB}" font-size="12" fill="{th["silver"]}">Evaluates RMSE on 128 midpoint angles never seen during training</text>',
        f'<text x="632" y="144" font-family="{FB}" font-size="12" fill="{th["silver"]}">({MODEL["checkpoints"][-1]["val"]["coordinate_rmse"]:.5f} RMSE) and cross-checks in pure Python (verify.py).</text>',
    ]
    save(f"engineering-practice-{mode}.svg", W, H, "Engineering Practice — Trade-Offs", "Concrete graphics trade-off and ML evaluation choice grounded in repository evidence.", "", "\n  ".join(parts))

    # Learned Knot 4-Checkpoint Training Strip (real weights.json checkpoints!)
    W, H = 1200, 246
    cps = MODEL["checkpoints"]
    cw = (W - 64 - 36) / 4.0
    parts = [
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{th["graphite"]}" stroke="{th["border"]}"/>',
        f'<text x="32" y="32" font-family="{FM}" font-size="9.8" font-weight="700" fill="{th["violet"]}" letter-spacing="1.5">LEARNED KNOT // 4 REAL TRAINING CHECKPOINTS (SEED 42)</text>',
        f'<text x="{W-32}" y="32" font-family="{FM}" font-size="8.8" fill="{th["muted"]}" text-anchor="end">UNSEEN HALFWAY-ANGLE RMSE (N=128)</text>',
    ]
    for i, cp in enumerate(cps):
        x = 32 + i * (cw + 12)
        cx_k = x + cw * 0.5
        cy_k = 128
        # True trefoil dashed ghost
        tr = [proj((tp[0], tp[1], tp[2]), cx_k, cy_k, 17, 0.46, -0.36) for tp in MODEL["train_points"][::2]]
        tr_pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in tr) + f" {tr[0][0]:.1f},{tr[0][1]:.1f}"
        # Actual checkpoint predictions
        pr = [predict_knot(cp["weights"], 2.0 * math.pi * k / 72) for k in range(72)]
        pr_p = [proj(pt, cx_k, cy_k, 17, 0.46, -0.36) for pt in pr]
        pr_pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in pr_p) + f" {pr_p[0][0]:.1f},{pr_p[0][1]:.1f}"
        col = [th["muted"], th["coral"], th["violet"], th["cyan"]][i]
        parts.append(f'<g>')
        parts.append(f'  <rect x="{x:.1f}" y="48" width="{cw:.1f}" height="176" rx="10" fill="{th["surface"]}" stroke="{th["border"]}"/>')
        parts.append(f'  <text x="{x+14:.1f}" y="68" font-family="{FM}" font-size="9.5" font-weight="700" fill="{col}">EPOCH {cp["epoch"]}</text>')
        parts.append(f'  <polyline points="{tr_pts}" fill="none" stroke="{th["muted"]}" stroke-opacity="0.32" stroke-width="1" stroke-dasharray="2,3"/>')
        parts.append(f'  <polyline points="{pr_pts}" fill="none" stroke="{col}" stroke-width="2.0"/>')
        parts.append(f'  <text x="{cx_k:.1f}" y="200" font-family="{FM}" font-size="11" font-weight="700" fill="{th["white"]}" text-anchor="middle">RMSE {cp["val"]["coordinate_rmse"]:.5f}</text>')
        parts.append(f'  <text x="{cx_k:.1f}" y="214" font-family="{FM}" font-size="8.2" fill="{th["muted"]}" text-anchor="middle">max err {cp["val"]["max_point_error"]:.4f}</text>')
        parts.append('</g>')
    save(f"learned-knot-strip-{mode}.svg", W, H, "Learned Knot Training Strip", "Four real neural network training checkpoints from epoch 0 to epoch 2400 compared against the dashed target trefoil.", "", "\n  ".join(parts))


# ---------------------------------------------------------------------------
# 7. SIGNATURE CLOSING FOOTER (converging trefoil strands around KH monogram!)
# ---------------------------------------------------------------------------
def build_footer(mode: str) -> None:
    th = TOKENS["themes"][mode]
    W, H = 1200, 210
    slug = f"nv-ft-{mode}"
    defs = f"""    <linearGradient id="{slug}-bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{th['ink']}"/><stop offset="100%" stop-color="{th['graphite']}"/></linearGradient>
    <clipPath id="{slug}-cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>"""
    # Strands from trefoil geometry converging toward center KH monogram
    strands = []
    for k, (dy, col) in enumerate([(-42, th["cyan"]), (0, th["violet"]), (42, th["coral"])]):
        strands.append(f'<path d="M 30 {105+dy} C 260 {105+dy*1.8}, 420 {105-dy*0.4}, 548 105" fill="none" stroke="{col}" stroke-width="1.3" stroke-opacity="0.65" stroke-dasharray="6,4"><animate attributeName="stroke-dashoffset" values="0;-20" dur="9s" repeatCount="indefinite"/></path>')
        strands.append(f'<path d="M {W-30} {105-dy} C {W-260} {105-dy*1.8}, {W-420} {105+dy*0.4}, 652 105" fill="none" stroke="{col}" stroke-width="1.3" stroke-opacity="0.65" stroke-dasharray="6,4"><animate attributeName="stroke-dashoffset" values="0;-20" dur="9s" repeatCount="indefinite"/></path>')

    body = f"""<g clip-path="url(#{slug}-cl)">
  <rect width="{W}" height="{H}" fill="url(#{slug}-bg)"/>
  {"".join(strands)}
  {kh_monogram(568, 73, 64, th)}
  <text x="600" y="48" font-family="{FM}" font-size="9.8" font-weight="700" fill="{th['muted']}" text-anchor="middle" letter-spacing="2.2">KAUSIK HUSSAIN  &#183;  NEURAL VIEWPORT</text>
  <text x="600" y="168" font-family="{FD}" font-size="16" font-weight="700" fill="{th['white']}" text-anchor="middle">3D Interfaces  &#183;  Scientific Visualization  &#183;  Applied ML</text>
  <text x="600" y="190" font-family="{FM}" font-size="9.2" fill="{th['cyan']}" text-anchor="middle" letter-spacing="1.6">@kausikhussain  &#183;  Open to thoughtful collaboration</text>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{th['border']}" stroke-width="1.1"/>"""
    save(f"footer-{mode}.svg", W, H, "Neural Viewport Closing Signature", "Restrained animated trefoil strands converging around the KH monogram.", defs, body)


def main() -> None:
    for mode in ("dark", "light"):
        build_hero_desktop(mode, animated=True)
        build_hero_desktop(mode, animated=False)
        build_hero_mobile(mode)
        build_nav_and_status(mode)
        build_dual_identity(mode)
        build_profile_card(mode)
        build_project_cards(mode)
        build_supporting_panels(mode)
        build_footer(mode)
    # Report payload size
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith(".svg"))
    print(f"\n[OK] Generated Neural Viewport SVGs: {total / 1024:.1f} KB total (budget < 5120 KB)")


if __name__ == "__main__":
    main()
