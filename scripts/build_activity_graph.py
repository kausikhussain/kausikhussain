"""build_activity_graph.py — Generates 52-week contribution bar/area chart SVG from real GitHub data."""

from __future__ import annotations

from analytics_theme import (
    FONT_BODY, FONT_MONO, PALETTE as P,
    esc, fmt_date_short, load_stats, svg_card, write_out,
)


def main() -> None:
    data = load_stats()
    weeks = data["contributions"].get("weekly", [])
    W, H = 1200, 236
    pl, pr, pt, pb = 54, 34, 60, 42
    cw = W - pl - pr
    ch = H - pt - pb

    defs = f"""    <linearGradient id="ag-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <linearGradient id="ag-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{P['cyan']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{P['cyan']}" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="ag-stroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{P['violet']}"/>
      <stop offset="50%" stop-color="{P['blue']}"/>
      <stop offset="100%" stop-color="{P['cyan']}"/>
    </linearGradient>
    <clipPath id="ag-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    p = [
        '<g clip-path="url(#ag-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#ag-bg)"/>',
        f'  <text x="28" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{P["cyan"]}" letter-spacing="1.6">WEEKLY CONTRIBUTION CADENCE // 52 WEEKS</text>',
    ]

    if not weeks:
        p.append(f'  <text x="{W/2}" y="{H/2}" font-family="{FONT_BODY}" font-size="13" fill="{P["fg2"]}" text-anchor="middle">No weekly contribution data available yet.</text>')
    else:
        counts = [w["count"] for w in weeks]
        max_c = max(counts) or 1
        peak_idx = counts.index(max_c)
        avg_c = sum(counts) / len(counts)
        p.append(f'  <text x="{W - 28}" y="34" font-family="{FONT_MONO}" font-size="9.5" fill="{P["fg2"]}" text-anchor="end">PEAK: {max_c} / wk  &#183;  AVG: {avg_c:.1f} / wk</text>')

        # Horizontal grid lines
        for frac in (0.0, 0.5, 1.0):
            gy = pt + ch * (1.0 - frac)
            gv = int(round(max_c * frac))
            p.append(f'  <line x1="{pl}" y1="{gy:.1f}" x2="{W - pr}" y2="{gy:.1f}" stroke="{P["grid"]}" stroke-width="0.8" stroke-dasharray="{"2,4" if frac > 0 else ""}"/>')
            p.append(f'  <text x="{pl - 10}" y="{gy + 3.5:.1f}" font-family="{FONT_MONO}" font-size="9" fill="{P["fg3"]}" text-anchor="end">{gv}</text>')

        step = cw / max(1, len(weeks) - 1)
        bw = max(4.0, (cw / len(weeks)) * 0.56)
        line_pts = []
        for i, wk in enumerate(weeks):
            cx = pl + i * step
            bh = (wk["count"] / max_c) * ch
            by = pt + ch - bh
            col = P["mint"] if i == peak_idx else (P["cyan"] if wk["count"] >= avg_c else P["blue"])
            if wk["count"] > 0:
                p.append(f'  <rect x="{cx - bw/2:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{max(2.0, bh):.1f}" rx="2" fill="{col}" fill-opacity="{0.78 if i == peak_idx else 0.30}"/>')
            line_pts.append((cx, by))

        # Smooth area + polyline
        poly_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in line_pts)
        area_str = f"{line_pts[0][0]:.1f},{pt + ch:.1f} " + poly_str + f" {line_pts[-1][0]:.1f},{pt + ch:.1f}"
        p.append(f'  <polygon points="{area_str}" fill="url(#ag-area)"/>')
        p.append(f'  <polyline points="{poly_str}" fill="none" stroke="url(#ag-stroke)" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>')

        # Peak beacon
        px, py = line_pts[peak_idx]
        p.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{P["bg0"]}" stroke="{P["mint"]}" stroke-width="1.8"/>')
        lbl_x = min(max(px, pl + 60), W - pr - 60)
        p.append(f'  <text x="{lbl_x:.1f}" y="{max(52, py - 10):.1f}" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" fill="{P["mint"]}" text-anchor="middle">{max_c} ({fmt_date_short(weeks[peak_idx]["week_start"])})</text>')

        # X labels (start, mid, end)
        for idx in sorted({0, len(weeks) // 4, len(weeks) // 2, 3 * len(weeks) // 4, len(weeks) - 1}):
            lx = pl + idx * step
            anchor = "start" if idx == 0 else ("end" if idx == len(weeks) - 1 else "middle")
            p.append(f'  <text x="{lx:.1f}" y="{H - 16}" font-family="{FONT_MONO}" font-size="8.8" fill="{P["fg3"]}" text-anchor="{anchor}">{weeks[idx]["week_start"]}</text>')

    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>')
    write_out("activity-weekly.svg", svg_card(W, H, "activity-weekly", "Weekly Contribution Activity", "52-week contribution cadence derived from real GitHub contribution counts.", defs, "\n".join(p)))


if __name__ == "__main__":
    main()
