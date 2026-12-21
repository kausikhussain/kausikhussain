"""
build_spatial_activity.py — Generates 3D isometric contribution grid SVGs (dark + light)
from real 365-day GitHub contribution counts, using height-extruded cuboids in the
Neural × Spatial palette (Electric Cyan -> Spatial Blue -> Neural Violet -> Mint).
"""

from __future__ import annotations

import datetime as dt
from typing import List, Tuple
from analytics_theme import (
    FONT_MONO, LIGHT_PALETTE, PALETTE,
    esc, fmt_date_short, fmt_num, load_stats, svg_card, write_out,
)


def hex_scale(mode: str, level: int) -> Tuple[str, str, str]:
    """Return (top_face, left_face, right_face) for contribution level 0..4."""
    if mode == "dark":
        return {
            0: ("#151E31", "#101727", "#0C1220"),
            1: ("#1E4468", "#163350", "#11263D"),
            2: ("#3B66C9", "#2C4DA0", "#223B7D"),
            3: ("#7E5CE6", "#6244C0", "#4D3399"),
            4: ("#62E6FF", "#2FB4D4", "#1E8CA8"),
        }[max(0, min(4, level))]
    return {
        0: ("#E4ECF7", "#D4DFEE", "#C4D2E6"),
        1: ("#93C5FD", "#60A5FA", "#3B82F6"),
        2: ("#6078EE", "#4F62CC", "#3E4EA8"),
        3: ("#8B5CF6", "#7C3AED", "#6D28D9"),
        4: ("#06B6D4", "#0891B2", "#0E7490"),
    }[max(0, min(4, level))]


def build_iso(data: dict, mode: str) -> str:
    t = PALETTE if mode == "dark" else LIGHT_PALETTE
    cc = data["contributions"]
    days: List[dict] = cc.get("days", [])
    W, H = 1200, 396

    defs = f"""    <linearGradient id="iso-bg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <radialGradient id="iso-glow-{mode}" cx="50%" cy="54%" r="48%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="iso-clip-{mode}"><rect width="{W}" height="{H}" rx="16"/></clipPath>"""

    p = [
        f'<g clip-path="url(#iso-clip-{mode})">',
        f'  <rect width="{W}" height="{H}" fill="url(#iso-bg-{mode})"/>',
        f'  <rect width="{W}" height="{H}" fill="url(#iso-glow-{mode})"/>',
        f'  <text x="34" y="34" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t["cyan"]}" letter-spacing="1.6">SPATIAL CONTRIBUTION FIELD // 3D ISOMETRIC</text>',
        f'  <text x="{W - 34}" y="34" font-family="{FONT_MONO}" font-size="9.5" fill="{t["fg2"]}" text-anchor="end">{esc(fmt_num(cc.get("total_last_year")))} contributions  &#183;  {esc(fmt_date_short(cc.get("window_start")))} &#8211; {esc(fmt_date_short(cc.get("window_end")))}</text>',
    ]

    if not days:
        p.append(f'  <text x="{W/2}" y="{H/2}" font-family="{FONT_MONO}" font-size="13" fill="{t["fg2"]}" text-anchor="middle">Contribution calendar unavailable.</text>')
    else:
        # Group into Sunday-indexed week columns (52-53 cols x 7 rows)
        first_d = dt.date.fromisoformat(days[0]["date"])
        # GitHub Sunday=0..Saturday=6 offset
        pad_start = (first_d.weekday() + 1) % 7
        cells = ([None] * pad_start) + days
        n_cols = (len(cells) + 6) // 7
        max_cnt = max((d["count"] for d in days if isinstance(d.get("count"), int)), default=1) or 1

        # Isometric basis vectors sized cleanly inside 1200 x 396
        dx = 10.6   # step along week axis
        dy = 5.3
        rx = -11.6  # step along day-of-week axis
        ry = 5.8
        ox = 420.0  # origin near upper-center-left
        oy = 76.0
        # Auto-center horizontally based on n_cols
        mid_x = ox + (n_cols - 1) * 0.5 * dx + 3.0 * rx
        ox += (W * 0.5 - mid_x)
        mid_y = oy + (n_cols - 1) * 0.5 * dy + 3.0 * ry
        oy += (220.0 - mid_y)

        # Draw back-to-front (col ascending, row ascending)
        for col in range(n_cols):
            for row in range(7):
                idx = col * 7 + row
                if idx >= len(cells) or cells[idx] is None:
                    continue
                d = cells[idx]
                lvl = int(d.get("level", 0) or 0)
                cnt = d.get("count")
                if isinstance(cnt, int):
                    h = 3.5 if cnt == 0 else (6.5 + (cnt / max_cnt) * 58.0)
                else:
                    h = 3.5 + lvl * 12.0

                cx = ox + col * dx + row * rx
                cy = oy + col * dy + row * ry
                top_c, left_c, right_c = hex_scale(mode, lvl)

                # Diamond half-vectors (slightly shrunk for crisp grid gap)
                ux, uy = dx * 0.42, dy * 0.42
                vx, vy = rx * 0.42, ry * 0.42

                # Base 4 corners: top(N), right(E), bottom(S), left(W)
                n_pt = (cx - ux - vx, cy - uy - vy)
                e_pt = (cx + ux - vx, cy + uy - vy)
                s_pt = (cx + ux + vx, cy + uy + vy)
                w_pt = (cx - ux + vx, cy - uy + vy)

                # Extruded top face corners (-h in y)
                tn = (n_pt[0], n_pt[1] - h)
                te = (e_pt[0], e_pt[1] - h)
                ts = (s_pt[0], s_pt[1] - h)
                tw = (w_pt[0], w_pt[1] - h)

                # Left face (W -> S)
                p.append(f'  <polygon points="{tw[0]:.1f},{tw[1]:.1f} {ts[0]:.1f},{ts[1]:.1f} {s_pt[0]:.1f},{s_pt[1]:.1f} {w_pt[0]:.1f},{w_pt[1]:.1f}" fill="{left_c}"/>')
                # Right face (S -> E)
                p.append(f'  <polygon points="{ts[0]:.1f},{ts[1]:.1f} {te[0]:.1f},{te[1]:.1f} {e_pt[0]:.1f},{e_pt[1]:.1f} {s_pt[0]:.1f},{s_pt[1]:.1f}" fill="{right_c}"/>')
                # Top face
                p.append(f'  <polygon points="{tn[0]:.1f},{tn[1]:.1f} {te[0]:.1f},{te[1]:.1f} {ts[0]:.1f},{ts[1]:.1f} {tw[0]:.1f},{tw[1]:.1f}" fill="{top_c}"/>')
                # Subtle SMIL beacon above peak active day(s)
                if isinstance(cnt, int) and cnt == max_cnt and cnt > 0:
                    px_b = (tn[0] + ts[0]) * 0.5
                    py_b = (tn[1] + ts[1]) * 0.5 - 8.0
                    p.append(f'  <circle cx="{px_b:.1f}" cy="{py_b:.1f}" r="3.6" fill="{t["mint"]}"><animate attributeName="opacity" values="1;0.25;1" dur="2.6s" repeatCount="indefinite"/></circle>')

        # Coordinate axis annotation labels
        p.append(f'  <text x="190" y="{H - 58}" font-family="{FONT_MONO}" font-size="8.2" fill="{t["fg3"]}" letter-spacing="1.2">SUN &#8211; SAT</text>')
        p.append(f'  <text x="{W - 220}" y="94" font-family="{FONT_MONO}" font-size="8.2" fill="{t["fg3"]}" letter-spacing="1.2">WEEKS &#8594;</text>')

        # Legend at bottom-right
        p.append(f'  <text x="34" y="{H - 22}" font-family="{FONT_MONO}" font-size="9" fill="{t["fg3"]}">HEIGHT = DAILY CONTRIBUTION COUNT  &#183;  SOURCE: {esc(cc.get("source","").upper())}</text>')
        lx = W - 208
        p.append(f'  <text x="{lx - 10}" y="{H - 22}" font-family="{FONT_MONO}" font-size="9" fill="{t["fg3"]}" text-anchor="end">Less</text>')
        for lv in range(5):
            tc, _, _ = hex_scale(mode, lv)
            p.append(f'  <rect x="{lx + lv * 16}" y="{H - 31}" width="11" height="11" rx="2" fill="{tc}"/>')
        p.append(f'  <text x="{lx + 86}" y="{H - 22}" font-family="{FONT_MONO}" font-size="9" fill="{t["fg3"]}">More</text>')

    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>')
    return svg_card(W, H, f"contribution-3d-{mode}", "3D Isometric Contribution Grid", "Height-extruded 3D isometric visualization of real GitHub contribution activity over the past year.", defs, "\n".join(p))


def main() -> None:
    data = load_stats()
    write_out("contribution-3d-dark.svg", build_iso(data, "dark"))
    write_out("contribution-3d-light.svg", build_iso(data, "light"))


if __name__ == "__main__":
    main()
