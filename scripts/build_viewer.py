"""build_viewer.py — Builds the offline self-contained interactive Learned Knot viewer.html."""

from __future__ import annotations

import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LK_DIR = os.path.join(REPO, "experiments", "learned-knot")


def main() -> None:
    w = json.load(open(os.path.join(LK_DIR, "weights.json"), encoding="utf-8"))
    compact = json.dumps(
        {
            "architecture": w["architecture"],
            "parameter_count": w["parameter_count"],
            "seed": w["seed"],
            "train_points": w["train_points"],
            "checkpoints": [
                {"epoch": c["epoch"], "train": c["train"], "val": c["val"], "weights": c["weights"]}
                for c in w["checkpoints"]
            ],
        },
        separators=(",", ":"),
    )

    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Learned Knot — Interactive Neural Viewport Viewer</title>
<style>
  :root {
    --ink: #090C15; --graphite: #151A29; --border: #26304A;
    --white: #F4F6FF; --silver: #AEB8CE; --cyan: #62D9FF; --violet: #AB96FF; --coral: #FF885F;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--ink); color: var(--white);
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    min-height: 100vh; display: flex; flex-direction: column;
  }
  header {
    padding: 14px 22px; border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
    background: #0D1220;
  }
  .brand { font-family: 'JetBrains Mono', Consolas, monospace; font-size: 12px; letter-spacing: 0.12em; color: var(--cyan); font-weight: 700; }
  .sub { font-size: 11px; color: var(--silver); font-family: 'JetBrains Mono', Consolas, monospace; }
  main { flex: 1; display: grid; grid-template-columns: 1fr 318px; }
  @media (max-width: 820px) { main { grid-template-columns: 1fr; } }
  .stage { position: relative; min-height: 460px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
  canvas { width: 100%; height: 100%; display: block; cursor: grab; touch-action: none; }
  canvas:active { cursor: grabbing; }
  .hint {
    position: absolute; bottom: 14px; left: 16px; right: 16px; font-family: 'JetBrains Mono', Consolas, monospace;
    font-size: 11px; color: var(--silver); opacity: 0.85; pointer-events: none;
  }
  aside {
    background: var(--graphite); border-left: 1px solid var(--border);
    padding: 20px; display: flex; flex-direction: column; gap: 16px;
  }
  @media (max-width: 820px) { aside { border-left: 0; border-top: 1px solid var(--border); } }
  h2 { margin: 0; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--silver); font-family: 'JetBrains Mono', Consolas, monospace; }
  .metric-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .metric { background: var(--ink); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; }
  .metric .k { font-size: 10px; color: var(--silver); font-family: 'JetBrains Mono', Consolas, monospace; text-transform: uppercase; }
  .metric .v { font-size: 19px; font-weight: 700; margin-top: 4px; font-family: 'JetBrains Mono', Consolas, monospace; color: var(--cyan); }
  .v.coral { color: var(--coral); }
  label { font-size: 12px; color: var(--silver); display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
  input[type=range] { width: 100%; accent-color: var(--violet); }
  .row { display: flex; gap: 8px; flex-wrap: wrap; }
  button {
    background: var(--ink); color: var(--white); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 11px; font-size: 11.5px; cursor: pointer;
    font-family: 'JetBrains Mono', Consolas, monospace;
  }
  button:hover, button:focus-visible { border-color: var(--cyan); outline: none; }
  button.active { border-color: var(--coral); color: var(--coral); }
  .note { font-size: 12px; color: var(--silver); line-height: 1.55; border-top: 1px solid var(--border); padding-top: 12px; }
  code { color: var(--violet); font-family: 'JetBrains Mono', Consolas, monospace; font-size: 11px; }
</style>
</head>
<body>
<header>
  <div><span class="brand">KH // LEARNED KNOT</span> &nbsp; <span>2 &#8594; 32 &#8594; 32 &#8594; 3 Coordinate MLP (1,251 params &#183; seed 42)</span></div>
  <div class="sub">LOCAL VIEWER &#8212; SAME WEIGHTS AS README COVER</div>
</header>
<main>
  <div class="stage">
    <canvas id="c" aria-label="Interactive 3D Learned Knot trefoil viewer" tabindex="0"></canvas>
    <div class="hint">Drag / Arrow keys: orbit &#183; Space: spin &#183; P: points &#183; T: target &#183; W: wire &#183; 1&#8211;4: checkpoint &#183; R: reset</div>
  </div>
  <aside>
    <h2>Checkpoint &amp; Evaluation</h2>
    <div>
      <label for="cp"><span>Epoch <strong id="epLbl">2400</strong></span><span id="cpStep">4 / 4</span></label>
      <input id="cp" type="range" min="0" max="3" step="1" value="3" />
    </div>
    <div class="metric-grid">
      <div class="metric"><div class="k">Val RMSE</div><div class="v" id="mVal">0.00280</div></div>
      <div class="metric"><div class="k">Max Err</div><div class="v coral" id="mMax">0.00822</div></div>
    </div>
    <div class="row">
      <button id="btnSpin" class="active" aria-pressed="true">Auto-Spin</button>
      <button id="btnPts" class="active" aria-pressed="true">Train Points</button>
      <button id="btnTrue" aria-pressed="false">True Curve</button>
      <button id="btnWire" aria-pressed="false">Wireframe</button>
      <button id="btnReset">Reset View</button>
    </div>
    <div class="note">
      <strong>Model vs. Renderer:</strong> The MLP predicts 3D centerline points from <code>(cos t, sin t)</code>. This viewer wraps those live predictions in parallel-transport rings with depth sorting and Lambertian lighting.<br /><br />
      <strong>Unseen Split:</strong> Validation RMSE is evaluated on 128 angles halfway between the 128 uniform training samples.
    </div>
  </aside>
</main>
<script>
const MODEL = __MODEL_JSON__;
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
let rx = 0.52, ry = -0.42;
let spinning = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let showPts = true, showTrue = false, wire = false, cpIdx = 3, dragging = false, lx = 0, ly = 0;

function tanhLayer(x, W, b) {
  const out = new Array(b.length);
  for (let j = 0; j < b.length; j++) {
    let s = b[j];
    for (let i = 0; i < x.length; i++) s += x[i] * W[i][j];
    out[j] = Math.tanh(s);
  }
  return out;
}
function predict(w, t) {
  const h1 = tanhLayer([Math.cos(t), Math.sin(t)], w.W1, w.b1);
  const h2 = tanhLayer(h1, w.W2, w.b2);
  const out = [0, 0, 0];
  for (let j = 0; j < 3; j++) {
    let s = w.b3[j];
    for (let i = 0; i < h2.length; i++) s += h2[i] * w.W3[i][j];
    out[j] = s;
  }
  return out;
}
const truePt = t => [Math.sin(t) + 2*Math.sin(2*t), Math.cos(t) - 2*Math.cos(2*t), -1.12*Math.sin(3*t)];
const norm = v => { const m = Math.hypot(v[0],v[1],v[2])||1; return [v[0]/m,v[1]/m,v[2]/m]; };
const sub = (a,b) => [a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
function rot(p) {
  const cy = Math.cos(ry), sy = Math.sin(ry);
  const x1 = p[0]*cy + p[2]*sy, z1 = -p[0]*sy + p[2]*cy;
  const cx = Math.cos(rx), sx = Math.sin(rx);
  return [x1, p[1]*cx - z1*sx, p[1]*sx + z1*cx];
}
function proj(p, w, h) {
  const r = rot(p), fov = 9.0, d = fov / (fov - r[2]);
  const sc = Math.min(w, h) * 0.132;
  return [w*0.5 + r[0]*sc*d, h*0.5 - r[1]*sc*d, r[2]];
}
function mixHex(a, b, t) {
  const pa = parseInt(a.slice(1),16), pb = parseInt(b.slice(1),16);
  const r = ((pa>>16)&255) + (((pb>>16)&255)-((pa>>16)&255))*t;
  const g = ((pa>>8)&255) + (((pb>>8)&255)-((pa>>8)&255))*t;
  const bl = (pa&255) + ((pb&255)-(pa&255))*t;
  return `rgb(${r|0},${g|0},${bl|0})`;
}
const colorAt = u => u < 0.5 ? mixHex('#62D9FF', '#AB96FF', u*2) : mixHex('#AB96FF', '#FF885F', (u-0.5)*2);

let rings = [];
function rebuild() {
  const cp = MODEL.checkpoints[cpIdx];
  document.getElementById('epLbl').textContent = cp.epoch;
  document.getElementById('cpStep').textContent = (cpIdx+1) + ' / 4';
  document.getElementById('mVal').textContent = cp.val.coordinate_rmse.toFixed(5);
  document.getElementById('mMax').textContent = cp.val.max_point_error.toFixed(5);
  const N = 128, sides = 10, R = 0.36;
  const cl = Array.from({length: N}, (_, i) => predict(cp.weights, 2*Math.PI*i/N));
  rings = cl.map((p, i) => {
    const t = norm(sub(cl[(i+1)%N], cl[(i-1+N)%N]));
    const up = Math.abs(t[2]) < 0.9 ? [0,0,1] : [0,1,0];
    const n = norm(cross(t, up)), b = cross(t, n);
    return Array.from({length: sides}, (_, s) => {
      const a = 2*Math.PI*s/sides, ca = Math.cos(a)*R, sa = Math.sin(a)*R;
      return [p[0]+n[0]*ca+b[0]*sa, p[1]+n[1]*ca+b[1]*sa, p[2]+n[2]*ca+b[2]*sa];
    });
  });
}
function resize() {
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(1, rect.width * dpr);
  canvas.height = Math.max(1, rect.height * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
function draw() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = '#192136'; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.ellipse(w/2, h/2, Math.min(w,h)*0.42, Math.min(w,h)*0.16, 0, 0, Math.PI*2); ctx.stroke();

  if (showTrue) {
    ctx.strokeStyle = 'rgba(244,246,255,0.45)'; ctx.setLineDash([4,4]); ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (let i = 0; i <= 160; i++) {
      const q = proj(truePt(2*Math.PI*i/160), w, h);
      i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]);
    }
    ctx.stroke(); ctx.setLineDash([]);
  }
  const N = rings.length, S = rings[0].length, ld = norm([-0.5, 0.65, 0.55]);
  const quads = [];
  for (let i = 0; i < N; i++) {
    const ni = (i+1)%N;
    for (let s = 0; s < S; s++) {
      const ns = (s+1)%S;
      const a = rings[i][s], b = rings[ni][s], c = rings[ni][ns], d = rings[i][ns];
      const pa = proj(a,w,h), pb = proj(b,w,h), pc = proj(c,w,h), pd = proj(d,w,h);
      const za = (pa[2]+pb[2]+pc[2]+pd[2])*0.25;
      const rn = norm(cross(sub(rot(b),rot(a)), sub(rot(d),rot(a))));
      const lam = Math.max(0.12, Math.abs(dot(rn, ld)));
      quads.push({za, pts:[pa,pb,pc,pd], u: i/N, lam});
    }
  }
  quads.sort((a,b) => a.za - b.za);
  for (const q of quads) {
    ctx.beginPath();
    ctx.moveTo(q.pts[0][0], q.pts[0][1]);
    for (let k=1;k<4;k++) ctx.lineTo(q.pts[k][0], q.pts[k][1]);
    ctx.closePath();
    const col = colorAt(q.u);
    if (!wire) { ctx.globalAlpha = 0.25 + q.lam * 0.7; ctx.fillStyle = col; ctx.fill(); }
    ctx.globalAlpha = wire ? 0.7 : 0.26;
    ctx.strokeStyle = col; ctx.lineWidth = wire ? 0.9 : 0.45; ctx.stroke();
  }
  ctx.globalAlpha = 1;
  if (showPts) {
    for (let i = 0; i < MODEL.train_points.length; i += 2) {
      const q = proj(MODEL.train_points[i], w, h);
      ctx.fillStyle = '#F4F6FF'; ctx.globalAlpha = q[2] > 0 ? 0.92 : 0.3;
      ctx.beginPath(); ctx.arc(q[0], q[1], q[2] > 0 ? 2.4 : 1.5, 0, Math.PI*2); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }
  if (spinning && !dragging) ry += 0.008;
  requestAnimationFrame(draw);
}
canvas.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { if (!dragging) return; ry += (e.clientX-lx)*0.01; rx += (e.clientY-ly)*0.01; lx = e.clientX; ly = e.clientY; });
canvas.addEventListener('pointerup', () => dragging = false);
const setBtn = (id, on) => { const el = document.getElementById(id); el.classList.toggle('active', on); el.setAttribute('aria-pressed', on); };
document.getElementById('cp').addEventListener('input', e => { cpIdx = +e.target.value; rebuild(); });
document.getElementById('btnSpin').onclick = () => { spinning = !spinning; setBtn('btnSpin', spinning); };
document.getElementById('btnPts').onclick = () => { showPts = !showPts; setBtn('btnPts', showPts); };
document.getElementById('btnTrue').onclick = () => { showTrue = !showTrue; setBtn('btnTrue', showTrue); };
document.getElementById('btnWire').onclick = () => { wire = !wire; setBtn('btnWire', wire); };
document.getElementById('btnReset').onclick = () => { rx = 0.52; ry = -0.42; };
window.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft') ry -= 0.14;
  else if (e.key === 'ArrowRight') ry += 0.14;
  else if (e.key === 'ArrowUp') rx -= 0.14;
  else if (e.key === 'ArrowDown') rx += 0.14;
  else if (e.key === ' ') { e.preventDefault(); spinning = !spinning; setBtn('btnSpin', spinning); }
  else if (e.key.toLowerCase() === 'p') { showPts = !showPts; setBtn('btnPts', showPts); }
  else if (e.key.toLowerCase() === 't') { showTrue = !showTrue; setBtn('btnTrue', showTrue); }
  else if (e.key.toLowerCase() === 'w') { wire = !wire; setBtn('btnWire', wire); }
  else if (e.key.toLowerCase() === 'r') { rx = 0.52; ry = -0.42; }
  else if ('1234'.includes(e.key)) { cpIdx = +e.key - 1; document.getElementById('cp').value = cpIdx; rebuild(); }
});
window.addEventListener('resize', resize);
setBtn('btnSpin', spinning); resize(); rebuild(); draw();
</script>
</body>
</html>
""".replace("__MODEL_JSON__", compact)

    out = os.path.join(LK_DIR, "viewer.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"[OK] Built {out} ({len(html.encode('utf-8'))} B)")


if __name__ == "__main__":
    main()
