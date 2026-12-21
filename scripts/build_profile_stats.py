"""build_profile_stats.py — Generates profile-summary.svg and streak-summary.svg from real GitHub data."""

from __future__ import annotations

import math
from analytics_theme import (
    FONT_BODY, FONT_DISPLAY, FONT_MONO, PALETTE as P,
    esc, fmt_date_short, fmt_num, load_stats, svg_card, write_out,
)


def build_profile_summary(data: dict) -> str:
    W, H = 590, 260
    pr = data["profile"]
    cc = data["contributions"]
    win = f"{fmt_date_short(cc.get('window_start'))} – {fmt_date_short(cc.get('window_end'))}"

    defs = f"""    <linearGradient id="ps-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="ps-glow" cx="85%" cy="22%" r="45%">
      <stop offset="0%" stop-color="{P['cyan']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{P['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="ps-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    rows = [
        ("Public Repositories", fmt_num(pr.get("public_repos")), f"{pr.get('original_repos', 0)} original · {pr.get('fork_repos', 0)} forks", P["cyan"]),
        ("Public Stars Received", fmt_num(pr.get("total_stars_public")), "Across public repos", P["blue"]),
        ("Pull Requests (Public)", fmt_num(pr.get("prs_public_total")), "Authored all-time", P["violet"]),
        ("Issues (Public)", fmt_num(pr.get("issues_public_total")), "Authored all-time", P["lilac"]),
        ("Followers / Following", f"{pr.get('followers', 0)} / {pr.get('following', 0)}", f"Joined {pr.get('account_created', '—')}", P["mint"]),
    ]

    p = [
        '<g clip-path="url(#ps-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#ps-bg)"/>',
        f'  <rect width="{W}" height="{H}" fill="url(#ps-glow)"/>',
        f'  <text x="26" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{P["cyan"]}" letter-spacing="1.6">GITHUB TELEMETRY // PROFILE</text>',
        f'  <text x="{W - 26}" y="34" font-family="{FONT_MONO}" font-size="9" fill="{P["fg3"]}" text-anchor="end">PUBLIC SCOPE</text>',
        f'  <line x1="26" y1="48" x2="{W - 26}" y2="48" stroke="{P["border_soft"]}" stroke-width="1"/>',
    ]
    for idx, (label, value, sub, acc) in enumerate(rows):
        y = 76 + idx * 32
        p.append(f'  <circle cx="32" cy="{y - 4}" r="3" fill="{acc}"/>')
        p.append(f'  <text x="46" y="{y}" font-family="{FONT_BODY}" font-size="13" fill="{P["fg1"]}">{esc(label)}</text>')
        p.append(f'  <text x="358" y="{y}" font-family="{FONT_MONO}" font-size="10.2" fill="{P["fg3"]}" text-anchor="end">{esc(sub)}</text>')
        p.append(f'  <text x="{W - 26}" y="{y}" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700" fill="{P["fg0"]}" text-anchor="end">{esc(value)}</text>')
        if idx < len(rows) - 1:
            p.append(f'  <line x1="46" y1="{y + 11}" x2="{W - 26}" y2="{y + 11}" stroke="{P["border_soft"]}" stroke-width="0.6"/>')

    p.append(f'  <rect x="26" y="224" width="{W - 52}" height="22" rx="6" fill="{P["bg2"]}" stroke="{P["border_soft"]}" stroke-width="0.8"/>')
    p.append(f'  <text x="38" y="238.5" font-family="{FONT_MONO}" font-size="8.6" fill="{P["fg2"]}">DATA: {esc(data.get("source_mode","").upper())}  &#183;  WINDOW: {esc(win)}</text>')
    p.append(f'  <text x="{W - 38}" y="238.5" font-family="{FONT_MONO}" font-size="8.6" fill="{P["fg3"]}" text-anchor="end">{esc(data.get("generated_at",""))}</text>')
    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>')
    return svg_card(W, H, "profile-summary", "GitHub Profile Summary", f"Live public GitHub metrics for {data['username']} generated {data['generated_at']}.", defs, "\n".join(p))


def build_streak_summary(data: dict) -> str:
    W, H = 1200, 178
    cc = data["contributions"]
    st = cc["streaks"]
    total = cc.get("total_last_year")
    curr = st.get("current_streak")
    longest = st.get("longest_streak")
    active = st.get("active_days")
    total_days = st.get("total_days") or 365

    ring_r = 38
    circ = 2 * math.pi * ring_r
    ratio = min(1.0, (curr or 0) / max(1, longest or 1)) if isinstance(curr, int) else 0.0
    dash_off = circ * (1.0 - max(0.08, ratio))

    defs = f"""    <linearGradient id="st-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="st-glow" cx="50%" cy="46%" r="28%">
      <stop offset="0%" stop-color="{P['cyan']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{P['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="st-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    p = [
        '<g clip-path="url(#st-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#st-bg)"/>',
        f'  <rect width="{W}" height="{H}" fill="url(#st-glow)"/>',
        f'  <line x1="300" y1="28" x2="300" y2="150" stroke="{P["border_soft"]}" stroke-width="1"/>',
        f'  <line x1="600" y1="28" x2="600" y2="150" stroke="{P["border_soft"]}" stroke-width="1"/>',
        f'  <line x1="900" y1="28" x2="900" y2="150" stroke="{P["border_soft"]}" stroke-width="1"/>',
        # Col 1: Total Contributions (365d)
        f'  <text x="150" y="34" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{P["fg3"]}" text-anchor="middle" letter-spacing="1.4">LAST 365 DAYS</text>',
        f'  <text x="150" y="88" font-family="{FONT_DISPLAY}" font-size="40" font-weight="700" fill="{P["fg0"]}" text-anchor="middle">{esc(fmt_num(total))}</text>',
        f'  <text x="150" y="114" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{P["cyan"]}" text-anchor="middle">Total Contributions</text>',
        f'  <text x="150" y="138" font-family="{FONT_BODY}" font-size="11" fill="{P["fg2"]}" text-anchor="middle">{esc(fmt_date_short(cc.get("window_start")))} &#8211; {esc(fmt_date_short(cc.get("window_end")))}</text>',
        # Col 2: Current Streak w/ ring gauge
        f'  <text x="450" y="34" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{P["fg3"]}" text-anchor="middle" letter-spacing="1.4">CURRENT RUN</text>',
        f'  <circle cx="450" cy="82" r="{ring_r}" fill="none" stroke="{P["bg2"]}" stroke-width="5"/>',
        f'  <circle cx="450" cy="82" r="{ring_r}" fill="none" stroke="{P["cyan"]}" stroke-width="5" stroke-linecap="round" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{dash_off:.2f}" transform="rotate(-90 450 82)"/>',
        f'  <text x="450" y="92" font-family="{FONT_DISPLAY}" font-size="28" font-weight="700" fill="{P["fg0"]}" text-anchor="middle">{esc(fmt_num(curr))}</text>',
        f'  <text x="450" y="140" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{P["mint"]}" text-anchor="middle">Current Streak (Days)</text>',
        f'  <text x="450" y="158" font-family="{FONT_BODY}" font-size="10.5" fill="{P["fg2"]}" text-anchor="middle">{esc(fmt_date_short(st.get("current_start")))} &#8211; {esc(fmt_date_short(st.get("current_end")))}</text>',
        # Col 3: Longest Streak
        f'  <text x="750" y="34" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{P["fg3"]}" text-anchor="middle" letter-spacing="1.4">PEAK CONSISTENCY</text>',
        f'  <text x="750" y="88" font-family="{FONT_DISPLAY}" font-size="40" font-weight="700" fill="{P["violet"]}" text-anchor="middle">{esc(fmt_num(longest))}</text>',
        f'  <text x="750" y="114" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{P["lilac"]}" text-anchor="middle">Longest Streak (Days)</text>',
        f'  <text x="750" y="138" font-family="{FONT_BODY}" font-size="11" fill="{P["fg2"]}" text-anchor="middle">{esc(fmt_date_short(st.get("longest_start")))} &#8211; {esc(fmt_date_short(st.get("longest_end")))}</text>',
        # Col 4: Active Days
        f'  <text x="1050" y="34" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{P["fg3"]}" text-anchor="middle" letter-spacing="1.4">CADENCE</text>',
        f'  <text x="1050" y="88" font-family="{FONT_DISPLAY}" font-size="40" font-weight="700" fill="{P["blue"]}" text-anchor="middle">{esc(fmt_num(active))}</text>',
        f'  <text x="1050" y="114" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{P["fg1"]}" text-anchor="middle">Active Days</text>',
        f'  <text x="1050" y="138" font-family="{FONT_BODY}" font-size="11" fill="{P["fg2"]}" text-anchor="middle">Out of {total_days} calendar days</text>',
        '</g>',
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>',
    ]
    return svg_card(W, H, "streak-summary", "Contribution Summary & Streaks", f"Last 365 days contribution summary: {total} contributions, {curr}-day current streak, {longest}-day longest streak, {active} active days.", defs, "\n".join(p))


def main() -> None:
    data = load_stats()
    write_out("profile-summary.svg", build_profile_summary(data))
    write_out("streak-summary.svg", build_streak_summary(data))


if __name__ == "__main__":
    main()
