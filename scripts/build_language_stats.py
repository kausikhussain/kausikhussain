"""build_language_stats.py — Generates languages-repo.svg and languages-commit.svg from real GitHub data."""

from __future__ import annotations

import math
from typing import List, Tuple
from analytics_theme import (
    FONT_BODY, FONT_DISPLAY, FONT_MONO, LANG_COLORS, PALETTE as P,
    esc, load_stats, svg_card, write_out,
)


def donut_svg(items: List[Tuple[str, float]], cx: float, cy: float, r_out: float, r_in: float) -> str:
    total = sum(v for _, v in items) or 1.0
    ang = -math.pi / 2.0
    paths = []
    for name, val in items:
        frac = val / total
        sweep = frac * 2.0 * math.pi
        if sweep <= 0.001:
            continue
        col = LANG_COLORS.get(name, LANG_COLORS["Other"])
        if frac >= 0.999:
            paths.append(f'<circle cx="{cx}" cy="{cy}" r="{(r_out+r_in)/2:.1f}" fill="none" stroke="{col}" stroke-width="{r_out-r_in:.1f}"/>')
            break
        x1, y1 = cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out
        x2, y2 = cx + math.cos(ang + sweep) * r_out, cy + math.sin(ang + sweep) * r_out
        ix1, iy1 = cx + math.cos(ang + sweep) * r_in, cy + math.sin(ang + sweep) * r_in
        ix2, iy2 = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
        large = 1 if sweep > math.pi else 0
        d = (
            f"M {x1:.2f} {y1:.2f} A {r_out} {r_out} 0 {large} 1 {x2:.2f} {y2:.2f} "
            f"L {ix1:.2f} {iy1:.2f} A {r_in} {r_in} 0 {large} 0 {ix2:.2f} {iy2:.2f} Z"
        )
        paths.append(f'<path d="{d}" fill="{col}" stroke="{P["bg0"]}" stroke-width="1.6"/>')
        ang += sweep
    return "\n  ".join(paths)


def build_lang_card(slug: str, eyebrow: str, scope_label: str, items: List[Tuple[str, float]], center_val: str, center_lbl: str, empty_note: str) -> str:
    W, H = 590, 260
    defs = f"""    <linearGradient id="{slug}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{P['bg0']}"/><stop offset="100%" stop-color="{P['bg1']}"/>
    </linearGradient>
    <clipPath id="{slug}-clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>"""

    p = [
        f'<g clip-path="url(#{slug}-clip)">',
        f'  <rect width="{W}" height="{H}" fill="url(#{slug}-bg)"/>',
        f'  <text x="26" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{P["cyan"]}" letter-spacing="1.5">{esc(eyebrow)}</text>',
        f'  <text x="{W - 26}" y="34" font-family="{FONT_MONO}" font-size="9" fill="{P["fg3"]}" text-anchor="end">{esc(scope_label)}</text>',
        f'  <line x1="26" y1="48" x2="{W - 26}" y2="48" stroke="{P["border_soft"]}" stroke-width="1"/>',
    ]

    if not items:
        p.append(f'  <text x="{W/2}" y="142" font-family="{FONT_BODY}" font-size="13" fill="{P["fg2"]}" text-anchor="middle">{esc(empty_note)}</text>')
    else:
        top = items[:6]
        rest = sum(v for _, v in items[6:])
        if rest > 0:
            top.append(("Other", rest))
        total = sum(v for _, v in top) or 1.0
        for idx, (name, val) in enumerate(top):
            y = 82 + idx * 26
            col = LANG_COLORS.get(name, LANG_COLORS["Other"])
            pct = 100.0 * val / total
            p.append(f'  <rect x="28" y="{y - 10}" width="10" height="10" rx="2.5" fill="{col}"/>')
            p.append(f'  <text x="48" y="{y - 1}" font-family="{FONT_BODY}" font-size="12.5" font-weight="500" fill="{P["fg1"]}">{esc(name)}</text>')
            p.append(f'  <text x="220" y="{y - 1}" font-family="{FONT_MONO}" font-size="11" fill="{P["fg2"]}" text-anchor="end">{pct:.1f}%</text>')
            bar_w = max(4.0, 96.0 * (val / total))
            p.append(f'  <rect x="234" y="{y - 8}" width="96" height="5" rx="2.5" fill="{P["bg2"]}"/>')
            p.append(f'  <rect x="234" y="{y - 8}" width="{bar_w:.1f}" height="5" rx="2.5" fill="{col}"/>')

        p.append("  " + donut_svg(top, 456, 152, 74, 46))
        p.append(f'  <text x="456" y="150" font-family="{FONT_DISPLAY}" font-size="22" font-weight="700" fill="{P["fg0"]}" text-anchor="middle">{esc(center_val)}</text>')
        p.append(f'  <text x="456" y="168" font-family="{FONT_MONO}" font-size="8.8" fill="{P["fg3"]}" text-anchor="middle">{esc(center_lbl)}</text>')

    p.append('</g>')
    p.append(f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="{P["border"]}" stroke-width="1.1"/>')
    return svg_card(W, H, slug, eyebrow, f"Language distribution chart ({scope_label}).", defs, "\n".join(p))


def main() -> None:
    data = load_stats()
    langs = data["languages"]
    by_repo = [(x["name"], float(x["count"])) for x in langs.get("by_original_repo_count", [])]
    n_orig = data["profile"].get("original_repos", sum(int(v) for _, v in by_repo))
    write_out(
        "languages-repo.svg",
        build_lang_card(
            "languages-repo",
            "LANGUAGES // BY REPOSITORY",
            "ORIGINAL PUBLIC REPOS",
            by_repo,
            str(n_orig),
            "ORIG REPOS",
            "No language data available.",
        ),
    )

    by_commit = [(x["name"], float(x["count"])) for x in langs.get("by_commit_last_year", [])]
    by_bytes = [(x["name"], float(x["bytes"])) for x in langs.get("by_byte_size_original", [])]
    if by_commit:
        tot_c = int(sum(v for _, v in by_commit))
        card = build_lang_card(
            "languages-activity",
            "LANGUAGES // BY COMMITS",
            "LAST 365 DAYS (GRAPHQL)",
            by_commit,
            str(tot_c),
            "COMMITS",
            "No commit language breakdown available.",
        )
    elif by_bytes:
        total_kb = sum(v for _, v in by_bytes) / 1024.0
        card = build_lang_card(
            "languages-activity",
            "LANGUAGES // BY CODE SIZE",
            "ORIGINAL PUBLIC REPOS",
            by_bytes,
            f"{total_kb/1024:.1f}M" if total_kb > 1024 else f"{total_kb:.0f}K",
            "BYTES",
            "No byte-size breakdown available.",
        )
    else:
        # Honest fallback when running unauthenticated without GraphQL token: show top-repo bar breakdown
        # with explicit scope note instead of fabricating commit percentages!
        card = build_lang_card(
            "languages-activity",
            "LANGUAGES // COMMIT SHARE",
            "REQUIRES GITHUB_TOKEN",
            [],
            "—",
            "PENDING",
            "Populated automatically on GitHub Actions run (GraphQL commit scope).",
        )
    write_out("languages-commit.svg", card)

    # Also emit dedicated code-share-by-bytes card when byte data is available (6-panel telemetry!)
    if by_bytes:
        total_kb = sum(v for _, v in by_bytes) / 1024.0
        lbl = f"{total_kb/1024:.1f}M" if total_kb >= 1024 else f"{total_kb:.0f}K"
        bytes_card = build_lang_card(
            "languages-bytes",
            "LANGUAGES // BY CODE BYTES",
            "ORIG PUBLIC REPOS (EXCL. FORKS)",
            by_bytes,
            lbl,
            "TOTAL BYTES",
            "Byte-size breakdown populated by GitHub GraphQL.",
        )
    else:
        bytes_card = build_lang_card(
            "languages-bytes",
            "LANGUAGES // BY CODE BYTES",
            "REQUIRES GITHUB_TOKEN",
            [],
            "—",
            "PENDING",
            "Populated automatically on GitHub Actions run.",
        )
    write_out("languages-bytes.svg", bytes_card)


if __name__ == "__main__":
    main()
