"""build_activity_mix.py — Generates activity-mix.svg (590 x 236) from real GraphQL/REST stats."""

from __future__ import annotations

from analytics_theme import (
    FONT_BODY, FONT_DISPLAY, FONT_MONO, PALETTE as P,
    esc, fmt_num, load_stats, svg_card, write_out,
)


def main() -> None:
    data = load_stats()
    pr = data["profile"]
    cc = data["contributions"]
    st = cc["streaks"]

    W, H = 590, 236
    total_repos = max(1, int(pr.get("public_repos") or 1))
    orig = int(pr.get("original_repos") or 0)
    forks = int(pr.get("fork_repos") or 0)
    active = int(st.get("active_days") or 0)
    tot_days = max(1, int(st.get("total_days") or 365))
    commits = pr.get("commits_last_year")
    contributed = pr.get("repos_contributed_last_year")

    orig_pct = 100.0 * orig / total_repos
    active_pct = 100.0 * active / tot_days

    defs = f"""    <linearGradient id="am-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <clipPath id="am-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    p = [
        '<g clip-path="url(#am-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#am-bg)"/>',
        f'  <text x="24" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{P["violet"]}" letter-spacing="1.4">ENGINEERING MIX // VERIFIED SCOPE</text>',
        f'  <text x="{W - 24}" y="34" font-family="{FONT_MONO}" font-size="8.8" fill="{P["fg3"]}" text-anchor="end">{esc(data.get("source_mode","").upper())}</text>',
        f'  <line x1="24" y1="48" x2="{W - 24}" y2="48" stroke="{P["border_soft"]}" stroke-width="0.9"/>',
        # Bar 1: Original vs Forked public repos
        f'  <text x="24" y="76" font-family="{FONT_BODY}" font-size="12" font-weight="600" fill="{P["fg1"]}">Original vs Forked Public Repos</text>',
        f'  <text x="{W - 24}" y="76" font-family="{FONT_MONO}" font-size="10.2" fill="{P["cyan"]}" text-anchor="end">{orig} orig ({orig_pct:.0f}%) · {forks} forks</text>',
        f'  <rect x="24" y="86" width="{W - 48}" height="10" rx="5" fill="{P["bg3"]}"/>',
        f'  <rect x="24" y="86" width="{(W - 48) * orig / total_repos:.1f}" height="10" rx="5" fill="{P["cyan"]}"/>',
        # Bar 2: Active Days Ratio (365d window)
        f'  <text x="24" y="124" font-family="{FONT_BODY}" font-size="12" font-weight="600" fill="{P["fg1"]}">Active Calendar Days (Last Year)</text>',
        f'  <text x="{W - 24}" y="124" font-family="{FONT_MONO}" font-size="10.2" fill="{P["mint"]}" text-anchor="end">{active} / {tot_days} days ({active_pct:.0f}%)</text>',
        f'  <rect x="24" y="134" width="{W - 48}" height="10" rx="5" fill="{P["bg3"]}"/>',
        f'  <rect x="24" y="134" width="{(W - 48) * active / tot_days:.1f}" height="10" rx="5" fill="{P["mint"]}"/>',
        # Two bottom metric chips (Commits 365d + Repos Contributed 365d)
        f'  <rect x="24" y="162" width="262" height="52" rx="9" fill="{P["bg2"]}" stroke="{P["border_soft"]}"/>',
        f'  <text x="38" y="182" font-family="{FONT_MONO}" font-size="8.6" fill="{P["fg3"]}" letter-spacing="1.1">COMMITS (365D GRAPHQL)</text>',
        f'  <text x="38" y="204" font-family="{FONT_DISPLAY}" font-size="20" font-weight="700" fill="{P["fg0"]}">{esc(fmt_num(commits))}</text>',
        f'  <rect x="304" y="162" width="262" height="52" rx="9" fill="{P["bg2"]}" stroke="{P["border_soft"]}"/>',
        f'  <text x="318" y="182" font-family="{FONT_MONO}" font-size="8.6" fill="{P["fg3"]}" letter-spacing="1.1">REPOS CONTRIBUTED (365D)</text>',
        f'  <text x="318" y="204" font-family="{FONT_DISPLAY}" font-size="20" font-weight="700" fill="{P["violet"]}">{esc(fmt_num(contributed))}</text>',
        '</g>',
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>',
    ]
    write_out(
        "activity-mix.svg",
        svg_card(W, H, "activity-mix", "Engineering Activity Mix", "Original vs forked public repos, active-day ratio, 365-day commits, and repos contributed to.", defs, "\n".join(p)),
    )


if __name__ == "__main__":
    main()
