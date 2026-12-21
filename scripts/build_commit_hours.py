"""build_commit_hours.py — Generates commit-hours.svg from recent public PushEvents (IST UTC+5:30)."""

from __future__ import annotations

from analytics_theme import (
    FONT_BODY, FONT_MONO, PALETTE as P,
    esc, load_stats, svg_card, write_out,
)


def main() -> None:
    data = load_stats()
    hr = data.get("hourly", {})
    hours = hr.get("hours_ist", [0] * 24)
    sampled = hr.get("commits_sampled", 0)
    ev_n = hr.get("events_sampled", 0)
    win = f"{hr.get('window_start') or '—'} → {hr.get('window_end') or '—'}"

    W, H = 590, 236
    pl, pr, pt, pb = 42, 24, 62, 46
    cw, ch = W - pl - pr, H - pt - pb

    defs = f"""    <linearGradient id="ch-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <clipPath id="ch-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    p = [
        '<g clip-path="url(#ch-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#ch-bg)"/>',
        f'  <text x="24" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{P["cyan"]}" letter-spacing="1.4">COMMIT HOURS // IST (UTC+5:30)</text>',
        f'  <text x="{W - 24}" y="34" font-family="{FONT_MONO}" font-size="9" fill="{P["fg3"]}" text-anchor="end">{sampled} commits · {ev_n} pushes</text>',
        f'  <line x1="24" y1="48" x2="{W - 24}" y2="48" stroke="{P["border_soft"]}" stroke-width="0.9"/>',
    ]

    if sampled == 0:
        p.append(f'  <text x="{W/2}" y="140" font-family="{FONT_BODY}" font-size="12.5" fill="{P["fg2"]}" text-anchor="middle">No recent public PushEvent data in API window.</text>')
    else:
        max_h = max(hours) or 1
        peak_hr = hours.index(max_h)
        for frac in (0.0, 0.5, 1.0):
            gy = pt + ch * (1.0 - frac)
            p.append(f'  <line x1="{pl}" y1="{gy:.1f}" x2="{W - pr}" y2="{gy:.1f}" stroke="{P["grid"]}" stroke-width="0.7" stroke-dasharray="{"2,4" if frac > 0 else ""}"/>')
            p.append(f'  <text x="{pl - 8}" y="{gy + 3.5:.1f}" font-family="{FONT_MONO}" font-size="8.8" fill="{P["fg3"]}" text-anchor="end">{int(round(max_h * frac))}</text>')
        slot = cw / 24.0
        bw = slot * 0.66
        for h, cnt in enumerate(hours):
            bx = pl + h * slot + (slot - bw) * 0.5
            bh = (cnt / max_h) * ch if cnt > 0 else 2.0
            by = pt + ch - bh
            col = P["mint"] if h == peak_hr else (P["cyan"] if h >= 18 or h <= 2 else P["violet"] if cnt > 0 else P["bg2"])
            op = 0.95 if h == peak_hr else (0.72 if cnt > 0 else 0.55)
            p.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}" fill-opacity="{op:.2f}"/>')
        for h in (0, 6, 12, 18, 23):
            lx = pl + (h + 0.5) * slot
            p.append(f'  <text x="{lx:.1f}" y="{pt + ch + 16}" font-family="{FONT_MONO}" font-size="8.8" fill="{P["fg3"]}" text-anchor="middle">{h:02d}</text>')
        p.append(f'  <text x="24" y="{H - 12}" font-family="{FONT_MONO}" font-size="8.5" fill="{P["fg3"]}">PUBLIC EVENTS WINDOW: {esc(win)}</text>')
        p.append(f'  <text x="{W - 24}" y="{H - 12}" font-family="{FONT_MONO}" font-size="8.5" fill="{P["mint"]}" text-anchor="end">PEAK: {peak_hr:02d}:00 IST</text>')

    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>')
    write_out("commit-hours.svg", svg_card(W, H, "commit-hours", "Commit Hours Distribution (IST)", f"Distribution of {sampled} recent public push-event commits by hour in IST.", defs, "\n".join(p)))


if __name__ == "__main__":
    main()
