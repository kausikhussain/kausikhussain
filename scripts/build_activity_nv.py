"""
build_activity_nv.py — Generates the Neural Viewport automated GitHub activity suite
using data/tokens.json and authentic GitHub GraphQL/REST telemetry JSON.

Outputs inside ANALYTICS_DATA_DIR (default: assets/neural-viewport/activity):
  - landscape-3d-dark.svg / landscape-3d-light.svg
  - trace-animated-dark.svg / trace-animated-light.svg
  - panel-01-contributions.svg
  - panel-02-code-bytes.svg
  - panel-03-repo-langs.svg
  - panel-04-commit-langs.svg
  - panel-05-public-activity.svg
  - panel-06-commit-hours.svg
  - streak-summary.svg
  - weekly-52.svg
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
from typing import Dict, List, Tuple

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOKENS = json.load(open(os.path.join(REPO, "data", "tokens.json"), encoding="utf-8"))
OUT = os.environ.get("NV_ACTIVITY_DIR", os.path.join(REPO, "assets", "neural-viewport", "activity"))
STATS_PATH = os.environ.get("NV_STATS_PATH", os.path.join(OUT, "github_stats.json"))
os.makedirs(OUT, exist_ok=True)

FD, FB, FM = TOKENS["typography"]["display"], TOKENS["typography"]["body"], TOKENS["typography"]["mono"]
TH = TOKENS["themes"]["dark"]
L_COLORS = {
    "TypeScript": "#62D9FF", "JavaScript": "#8AB4FF", "Java": "#AB96FF",
    "Python": "#FF885F", "Kotlin": "#C4B5FD", "HTML": "#7DD3FC",
    "CSS": "#93C5FD", "Dart": "#38BDF8", "TeX": "#FDBA74", "Other": "#7C87A2",
}


def esc(s: object) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def fmt_n(v):
    return "N/A" if v is None else (f"{v:,}" if isinstance(v, int) else str(v))

def fmt_d(iso):
    if not iso:
        return "—"
    try:
        return dt.date.fromisoformat(str(iso)[:10]).strftime("%b %d, %Y")
    except Exception:
        return str(iso)

def save(name: str, w: int, h: int, title: str, desc: str, defs: str, body: str) -> None:
    slug = name.replace(".svg", "")
    xml = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="{slug}-t {slug}-d">\n'
        f'  <title id="{slug}-t">{esc(title)}</title>\n'
        f'  <desc id="{slug}-d">{esc(desc)}</desc>\n'
        f'  <defs>\n{defs}\n  </defs>\n{body}\n</svg>\n'
    )
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)
    print(f"  {name:34s} {len(xml.encode('utf-8')):7d} B")

def iso_ramp(mode: str, lv: int) -> Tuple[str, str, str]:
    if mode == "dark":
        return {
            0: ("#141A29", "#0F1422", "#0B0F1B"),
            1: ("#1C455E", "#153448", "#0F2636"),
            2: ("#4A6FD1", "#3856A8", "#2B4284"),
            3: ("#927CF2", "#755ED0", "#5A46A6"),
            4: ("#FF885F", "#D96640", "#B04E2E"),
        }[max(0, min(4, lv))]
    return {
        0: ("#E4EAF3", "#D4DCE9", "#C5CFE0"),
        1: ("#7DD3FC", "#38BDF8", "#0EA5E9"),
        2: ("#60A5FA", "#3B82F6", "#2563EB"),
        3: ("#A78BFA", "#8B5CF6", "#7C3AED"),
        4: ("#FB923C", "#F97316", "#EA580C"),
    }[max(0, min(4, lv))]


def build_landscape(data: dict, mode: str) -> None:
    t = TOKENS["themes"][mode]
    W, H = 1200, 400
    cc = data["contributions"]
    days = cc.get("days", [])
    defs = f'<linearGradient id="nv-l-{mode}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{t["ink"]}"/><stop offset="100%" stop-color="{t["graphite"]}"/></linearGradient><clipPath id="nv-lc-{mode}"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
    p = [
        f'<g clip-path="url(#nv-lc-{mode})">',
        f'  <rect width="{W}" height="{H}" fill="url(#nv-l-{mode})"/>',
        f'  <text x="32" y="34" font-family="{FM}" font-size="10" font-weight="700" fill="{t["cyan"]}" letter-spacing="1.6">CONTRIBUTION LANDSCAPE // 3D ISOMETRIC</text>',
        f'  <text x="{W-32}" y="34" font-family="{FM}" font-size="9.5" fill="{t["silver"]}" text-anchor="end">{esc(fmt_n(cc.get("total_last_year")))} contributions &#183; {esc(fmt_d(cc.get("window_start")))} &#8211; {esc(fmt_d(cc.get("window_end")))}</text>',
    ]
    if days:
        first_d = dt.date.fromisoformat(days[0]["date"])
        pad = (first_d.weekday() + 1) % 7
        cells = ([None] * pad) + days
        ncols = (len(cells) + 6) // 7
        max_c = max((d.get("count") or 0 for d in days), default=1) or 1
        dx, dy, rx, ry = 10.6, 5.3, -11.6, 5.8
        ox = W * 0.5 - ((ncols - 1) * 0.5 * dx + 3.0 * rx)
        oy = 224.0 - ((ncols - 1) * 0.5 * dy + 3.0 * ry)
        ux, uy, vx, vy = dx * 0.42, dy * 0.42, rx * 0.42, ry * 0.42
        for col in range(ncols):
            for row in range(7):
                idx = col * 7 + row
                if idx >= len(cells) or cells[idx] is None:
                    continue
                d = cells[idx]
                lv = int(d.get("level", 0) or 0)
                cnt = d.get("count")
                h = 3.5 if not cnt else (6.5 + (cnt / max_c) * 60.0)
                cx, cy = ox + col * dx + row * rx, oy + col * dy + row * ry
                tc, lc, rc = iso_ramp(mode, lv)
                n, e, s, w = (cx-ux-vx, cy-uy-vy), (cx+ux-vx, cy+uy-vy), (cx+ux+vx, cy+uy+vy), (cx-ux+vx, cy-uy+vy)
                p.append(f'  <polygon points="{w[0]:.1f},{w[1]-h:.1f} {s[0]:.1f},{s[1]-h:.1f} {s[0]:.1f},{s[1]:.1f} {w[0]:.1f},{w[1]:.1f}" fill="{lc}"/>')
                p.append(f'  <polygon points="{s[0]:.1f},{s[1]-h:.1f} {e[0]:.1f},{e[1]-h:.1f} {e[0]:.1f},{e[1]:.1f} {s[0]:.1f},{s[1]:.1f}" fill="{rc}"/>')
                p.append(f'  <polygon points="{n[0]:.1f},{n[1]-h:.1f} {e[0]:.1f},{e[1]-h:.1f} {s[0]:.1f},{s[1]-h:.1f} {w[0]:.1f},{w[1]-h:.1f}" fill="{tc}"/>')
    p.append(f'  <text x="32" y="{H-20}" font-family="{FM}" font-size="8.8" fill="{t["muted"]}">HEIGHT &amp; COLOR = DAILY CONTRIBUTIONS (ALL PUBLIC + GRAPHQL SCOPE)</text>')
    lx = W - 208
    p.append(f'  <text x="{lx-10}" y="{H-20}" font-family="{FM}" font-size="8.8" fill="{t["muted"]}" text-anchor="end">Less</text>')
    for lv in range(5):
        tc, _, _ = iso_ramp(mode, lv)
        p.append(f'  <rect x="{lx+lv*16}" y="{H-29}" width="11" height="11" rx="2" fill="{tc}"/>')
    p.append(f'  <text x="{lx+86}" y="{H-20}" font-family="{FM}" font-size="8.8" fill="{t["muted"]}">More</text>')
    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>')
    save(f"landscape-3d-{mode}.svg", W, H, "3D Isometric Contribution Landscape", f"Real contribution landscape ({fmt_n(cc.get('total_last_year'))} contributions).", defs, "\n".join(p))


def build_trace(data: dict, mode: str) -> None:
    """Original animated light trace traveling through REAL active days of the contribution grid."""
    t = TOKENS["themes"][mode]
    W, H = 1200, 184
    days = data["contributions"].get("days", [])
    defs = f'<clipPath id="tr-{mode}"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
    p = [
        f'<g clip-path="url(#tr-{mode})">',
        f'  <rect width="{W}" height="{H}" fill="{t["graphite"]}"/>',
        f'  <text x="28" y="30" font-family="{FM}" font-size="9.6" font-weight="700" fill="{t["coral"]}" letter-spacing="1.5">ACTIVE DAY TRACE // REAL CONTRIBUTION GRID</text>',
        f'  <text x="{W-28}" y="30" font-family="{FM}" font-size="8.8" fill="{t["muted"]}" text-anchor="end">LIGHT TRACES REAL ACTIVE DAYS</text>',
    ]
    if days:
        first_d = dt.date.fromisoformat(days[0]["date"])
        pad = (first_d.weekday() + 1) % 7
        cells = ([None] * pad) + days
        ncols = (len(cells) + 6) // 7
        gw = (W - 56) / ncols
        gh = 16.0
        ox, oy = 28.0, 48.0
        active_pts = []
        for col in range(ncols):
            for row in range(7):
                idx = col * 7 + row
                if idx >= len(cells) or cells[idx] is None:
                    continue
                d = cells[idx]
                lv = int(d.get("level", 0) or 0)
                x = ox + col * gw
                y = oy + row * gh
                col_f = iso_ramp(mode, lv)[0]
                p.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{max(4, gw-3.5):.1f}" height="12.5" rx="2.5" fill="{col_f}"/>')
                if lv >= 2:
                    active_pts.append((x + max(4, gw-3.5)*0.5, y + 6.25))
        if len(active_pts) >= 4:
            # Sample up to 28 real high-activity cells left-to-right for crisp trace path
            step = max(1, len(active_pts) // 28)
            sel = active_pts[::step]
            if sel[-1] != active_pts[-1]:
                sel.append(active_pts[-1])
            dpath = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in sel)
            p.append(f'  <path d="{dpath}" fill="none" stroke="{t["coral"]}" stroke-width="1.3" stroke-opacity="0.35"/>')
            p.append(f'  <circle r="7" fill="{t["coral"]}" fill-opacity="0.32"><animateMotion dur="9s" repeatCount="indefinite" path="{dpath}"/></circle>')
            p.append(f'  <circle r="3" fill="{t["white"]}"><animateMotion dur="9s" repeatCount="indefinite" path="{dpath}"/></circle>')
    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="{t["border"]}"/>')
    save(f"trace-animated-{mode}.svg", W, H, "Animated Contribution Trace", "A coral light pulse traveling across real active contribution days over the past year.", defs, "\n".join(p))


def panel_frame(slug: str, eyebrow: str, scope: str, body_inner: str, H: int = 216) -> None:
    W = 590
    body = (
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{TH["graphite"]}" stroke="{TH["border"]}"/>\n'
        f'<text x="24" y="32" font-family="{FM}" font-size="9.5" font-weight="700" fill="{TH["cyan"]}" letter-spacing="1.4">{esc(eyebrow)}</text>\n'
        f'<text x="{W-24}" y="32" font-family="{FM}" font-size="8.4" fill="{TH["muted"]}" text-anchor="end">{esc(scope)}</text>\n'
        f'<line x1="24" y1="44" x2="{W-24}" y2="44" stroke="{TH["borderSoft"]}"/>\n'
        f'{body_inner}'
    )
    save(f"{slug}.svg", W, H, eyebrow, f"{eyebrow} ({scope})", "", body)


def bar_rows(items: List[Tuple[str, float, str]], total: float) -> str:
    if not items:
        return f'<text x="295" y="132" font-family="{FB}" font-size="12" fill="{TH["silver"]}" text-anchor="middle">Data unavailable for this scope.</text>'
    out = []
    tot = total or sum(v for _, v, _ in items) or 1.0
    for i, (nm, val, disp) in enumerate(items[:6]):
        y = 72 + i * 24
        col = L_COLORS.get(nm, TH["cyan"])
        pct = 100.0 * val / tot
        bw = max(4.0, 220.0 * (val / tot))
        out.append(f'<circle cx="30" cy="{y-4}" r="3.5" fill="{col}"/>')
        out.append(f'<text x="44" y="{y}" font-family="{FB}" font-size="12" font-weight="600" fill="{TH["white"]}">{esc(nm)}</text>')
        out.append(f'<rect x="160" y="{y-8}" width="220" height="6" rx="3" fill="{TH["surface"]}"/>')
        out.append(f'<rect x="160" y="{y-8}" width="{bw:.1f}" height="6" rx="3" fill="{col}"/>')
        out.append(f'<text x="444" y="{y}" font-family="{FM}" font-size="10.2" fill="{TH["silver"]}" text-anchor="end">{pct:.1f}%</text>')
        out.append(f'<text x="566" y="{y}" font-family="{FM}" font-size="10" fill="{TH["muted"]}" text-anchor="end">{esc(disp)}</text>')
    return "\n".join(out)


def build_six_panels(data: dict) -> None:
    pr = data["profile"]
    cc = data["contributions"]
    st = cc["streaks"]
    lg = data["languages"]

    # Panel 1: Contributions & Active Days
    p1 = (
        f'<text x="28" y="88" font-family="{FD}" font-size="40" font-weight="800" fill="{TH["white"]}">{esc(fmt_n(cc.get("total_last_year")))}</text>'
        f'<text x="28" y="110" font-family="{FM}" font-size="10" font-weight="600" fill="{TH["cyan"]}">CONTRIBUTIONS (LAST 365 DAYS)</text>'
        f'<text x="330" y="88" font-family="{FD}" font-size="40" font-weight="800" fill="{TH["violet"]}">{esc(fmt_n(st.get("active_days")))}</text>'
        f'<text x="330" y="110" font-family="{FM}" font-size="10" font-weight="600" fill="{TH["violet"]}">ACTIVE DAYS / {st.get("total_days", 365)}</text>'
        f'<line x1="28" y1="132" x2="562" y2="132" stroke="{TH["borderSoft"]}"/>'
        f'<text x="28" y="158" font-family="{FB}" font-size="12" fill="{TH["silver"]}">Commits (GraphQL 365d): <tspan font-weight="700" fill="{TH["white"]}">{esc(fmt_n(pr.get("commits_last_year")))}</tspan> across <tspan font-weight="700" fill="{TH["white"]}">{esc(fmt_n(pr.get("repos_contributed_last_year")))}</tspan> repos</text>'
        f'<text x="28" y="182" font-family="{FM}" font-size="9.5" fill="{TH["muted"]}">WINDOW: {esc(fmt_d(cc.get("window_start")))} &#8211; {esc(fmt_d(cc.get("window_end")))}</text>'
    )
    panel_frame("panel-01-contributions", "01 // CONTRIBUTIONS & ACTIVE DAYS", "GRAPHQL 365D", p1)

    # Panel 2: Code share by language (bytes, original public repos)
    b_raw = lg.get("by_byte_size_original", [])
    b_tot = sum(x["bytes"] for x in b_raw) or 1
    b_items = [(x["name"], float(x["bytes"]), f"{x['bytes']/1024:.0f} KB") for x in b_raw[:6]]
    panel_frame("panel-02-code-bytes", "02 // CODE SHARE BY LANGUAGE", "BYTES · ORIG PUBLIC REPOS", bar_rows(b_items, float(b_tot)))

    # Panel 3: Repositories by primary language (original public repos)
    r_raw = lg.get("by_original_repo_count", [])
    r_tot = sum(x["count"] for x in r_raw) or 1
    r_items = [(x["name"], float(x["count"]), f"{x['count']} repos") for x in r_raw[:6]]
    panel_frame("panel-03-repo-langs", "03 // REPOS BY PRIMARY LANGUAGE", f"{pr.get('original_repos',0)} ORIG · FORKS EXCL.", bar_rows(r_items, float(r_tot)))

    # Panel 4: Recent commit distribution by language (last 365d GraphQL)
    c_raw = lg.get("by_commit_last_year", [])
    c_tot = sum(x["count"] for x in c_raw) or 1
    c_items = [(x["name"], float(x["count"]), f"{x['count']} cmts") for x in c_raw[:6]]
    panel_frame("panel-04-commit-langs", "04 // COMMITS BY LANGUAGE", "LAST 365D · GRAPHQL", bar_rows(c_items, float(c_tot)))

    # Panel 5: Public Engineering Activity
    prows = [
        ("Public Repositories", f"{pr.get('public_repos',0)} ({pr.get('original_repos',0)} orig · {pr.get('fork_repos',0)} forks)", TH["cyan"]),
        ("Stars Received (Public)", fmt_n(pr.get("total_stars_public")), TH["violet"]),
        ("Pull Requests (Public, All-Time)", fmt_n(pr.get("prs_public_total")), TH["coral"]),
        ("Issues Authored (Public, All-Time)", fmt_n(pr.get("issues_public_total")), TH["silver"]),
        ("Followers / Following", f"{pr.get('followers',0)} / {pr.get('following',0)}", TH["cyan"]),
    ]
    p5 = []
    for i, (lbl, val, col) in enumerate(prows):
        y = 74 + i * 28
        p5.append(f'<circle cx="30" cy="{y-4}" r="3" fill="{col}"/>')
        p5.append(f'<text x="44" y="{y}" font-family="{FB}" font-size="12.2" fill="{TH["silver"]}">{lbl}</text>')
        p5.append(f'<text x="566" y="{y}" font-family="{FM}" font-size="11.2" font-weight="700" fill="{TH["white"]}" text-anchor="end">{esc(val)}</text>')
    panel_frame("panel-05-public-activity", "05 // PUBLIC ENGINEERING ACTIVITY", "PUBLIC ACCOUNT SCOPE", "\n".join(p5))

    # Panel 6: Commit hours in Asia/Kolkata
    hr = data.get("hourly", {})
    hrs = hr.get("hours_ist", [0] * 24)
    sampled = hr.get("commits_sampled", 0)
    mx = max(hrs) or 1
    pk = hrs.index(mx)
    bars = []
    bw = (516 / 24.0) * 0.68
    for h, cnt in enumerate(hrs):
        bx = 42 + h * (516 / 24.0)
        bh = (cnt / mx) * 100.0 if cnt else 2.0
        col = TH["coral"] if h == pk else (TH["cyan"] if h >= 18 or h <= 2 else (TH["violet"] if cnt else TH["surface"]))
        bars.append(f'<rect x="{bx:.1f}" y="{166-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')
    for h in (0, 6, 12, 18, 23):
        bars.append(f'<text x="{42 + (h+0.4)*(516/24):.1f}" y="182" font-family="{FM}" font-size="8.6" fill="{TH["muted"]}" text-anchor="middle">{h:02d}</text>')
    bars.append(f'<text x="24" y="202" font-family="{FM}" font-size="8.2" fill="{TH["muted"]}">RECENT PUBLIC PUSHES: {sampled} ({esc(hr.get("window_start"))} &#8594; {esc(hr.get("window_end"))})</text>')
    bars.append(f'<text x="566" y="202" font-family="{FM}" font-size="8.2" fill="{TH["coral"]}" text-anchor="end">PEAK: {pk:02d}:00 IST</text>')
    panel_frame("panel-06-commit-hours", "06 // COMMIT HOURS (ASIA/KOLKATA)", "IST UTC+5:30", "\n".join(bars))


def build_streak_and_weekly(data: dict) -> None:
    cc = data["contributions"]
    st = cc["streaks"]
    W, H = 1200, 148
    body = (
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{TH["graphite"]}" stroke="{TH["border"]}"/>'
        f'<line x1="400" y1="26" x2="400" y2="122" stroke="{TH["borderSoft"]}"/><line x1="800" y1="26" x2="800" y2="122" stroke="{TH["borderSoft"]}"/>'
        f'<text x="200" y="34" font-family="{FM}" font-size="9" fill="{TH["muted"]}" text-anchor="middle" letter-spacing="1.4">TOTAL (365D)</text>'
        f'<text x="200" y="80" font-family="{FD}" font-size="38" font-weight="800" fill="{TH["white"]}" text-anchor="middle">{esc(fmt_n(cc.get("total_last_year")))}</text>'
        f'<text x="200" y="108" font-family="{FM}" font-size="9.5" fill="{TH["cyan"]}" text-anchor="middle">{esc(fmt_d(cc.get("window_start")))} &#8211; {esc(fmt_d(cc.get("window_end")))}</text>'
        f'<text x="600" y="34" font-family="{FM}" font-size="9" fill="{TH["muted"]}" text-anchor="middle" letter-spacing="1.4">CURRENT STREAK</text>'
        f'<text x="600" y="80" font-family="{FD}" font-size="38" font-weight="800" fill="{TH["coral"]}" text-anchor="middle">{esc(fmt_n(st.get("current_streak")))} d</text>'
        f'<text x="600" y="108" font-family="{FM}" font-size="9.5" fill="{TH["silver"]}" text-anchor="middle">{esc(fmt_d(st.get("current_start")))} &#8211; {esc(fmt_d(st.get("current_end")))}</text>'
        f'<text x="1000" y="34" font-family="{FM}" font-size="9" fill="{TH["muted"]}" text-anchor="middle" letter-spacing="1.4">LONGEST STREAK</text>'
        f'<text x="1000" y="80" font-family="{FD}" font-size="38" font-weight="800" fill="{TH["violet"]}" text-anchor="middle">{esc(fmt_n(st.get("longest_streak")))} d</text>'
        f'<text x="1000" y="108" font-family="{FM}" font-size="9.5" fill="{TH["silver"]}" text-anchor="middle">{esc(fmt_d(st.get("longest_start")))} &#8211; {esc(fmt_d(st.get("longest_end")))}</text>'
    )
    save("streak-summary.svg", W, H, "Streak Summary", "Current streak, longest streak, and 365-day contribution total.", "", body)

    # Weekly 52 complete weeks
    wks = cc.get("weekly", [])[-52:]
    W, H = 1200, 214
    pl, pr, pt, pb = 50, 30, 56, 38
    cw, ch = W - pl - pr, H - pt - pb
    defs = f'<linearGradient id="wk-st" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="{TH["violet"]}"/><stop offset="55%" stop-color="{TH["cyan"]}"/><stop offset="100%" stop-color="{TH["coral"]}"/></linearGradient>'
    counts = [w["count"] for w in wks] or [0]
    mc = max(counts) or 1
    pi = counts.index(mc)
    avg = sum(counts) / len(counts)
    p = [
        f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{TH["graphite"]}" stroke="{TH["border"]}"/>',
        f'<text x="28" y="32" font-family="{FM}" font-size="9.8" font-weight="700" fill="{TH["cyan"]}" letter-spacing="1.5">LAST 52 COMPLETE WEEKS</text>',
        f'<text x="{W-28}" y="32" font-family="{FM}" font-size="9" fill="{TH["silver"]}" text-anchor="end">PEAK {mc}/wk &#183; AVG {avg:.1f}/wk</text>',
    ]
    step = cw / max(1, len(wks) - 1)
    bw = max(4.0, (cw / max(1, len(wks))) * 0.56)
    lpts = []
    for i, wk in enumerate(wks):
        cx = pl + i * step
        bh = (wk["count"] / mc) * ch
        by = pt + ch - bh
        col = TH["coral"] if i == pi else (TH["cyan"] if wk["count"] >= avg else TH["violet"])
        if wk["count"] > 0:
            p.append(f'<rect x="{cx-bw/2:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{max(2, bh):.1f}" rx="2" fill="{col}" fill-opacity="{0.82 if i==pi else 0.30}"/>')
        lpts.append(f"{cx:.1f},{by:.1f}")
    p.append(f'<polyline points="{" ".join(lpts)}" fill="none" stroke="url(#wk-st)" stroke-width="1.9" stroke-linejoin="round"/>')
    if wks:
        for i in (0, len(wks)//2, len(wks)-1):
            p.append(f'<text x="{pl+i*step:.1f}" y="{H-14}" font-family="{FM}" font-size="8.6" fill="{TH["muted"]}" text-anchor="{"start" if i==0 else ("end" if i==len(wks)-1 else "middle")}">{wks[i]["week_start"]}</text>')
    save("weekly-52.svg", W, H, "Weekly Contribution Chart (52 Weeks)", "52-week contribution cadence chart from real GitHub data.", defs, "\n  ".join(p))


def main() -> None:
    data = json.load(open(STATS_PATH, encoding="utf-8-sig"))
    for mode in ("dark", "light"):
        build_landscape(data, mode)
        build_trace(data, mode)
    build_six_panels(data)
    build_streak_and_weekly(data)


if __name__ == "__main__":
    main()
