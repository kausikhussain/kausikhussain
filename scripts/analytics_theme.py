"""Shared Neural x Spatial Lab visual tokens and SVG helpers for analytics builders."""

from __future__ import annotations

import json
import os
from typing import Any, Dict

FONT_DISPLAY = "'Space Grotesk', 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FONT_BODY = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

PALETTE = {
    "bg0": "#080D18",
    "bg1": "#10182A",
    "bg2": "#161D31",
    "border": "#22304D",
    "border_soft": "#19243C",
    "grid": "#1B2844",
    "fg0": "#F4F7FF",
    "fg1": "#CBD5E1",
    "fg2": "#8796B7",
    "fg3": "#5B6B8E",
    "cyan": "#62E6FF",
    "blue": "#5A8BFF",
    "violet": "#9A7BFF",
    "lilac": "#C4B5FD",
    "mint": "#A7F3D0",
}

LIGHT_PALETTE = {
    "bg0": "#F6F8FC",
    "bg1": "#FFFFFF",
    "bg2": "#EDF2FA",
    "border": "#D1DCEB",
    "border_soft": "#E2E9F4",
    "grid": "#E1E8F4",
    "fg0": "#0B1325",
    "fg1": "#334155",
    "fg2": "#5A6B89",
    "fg3": "#7C8CA8",
    "cyan": "#0284C7",
    "blue": "#2563EB",
    "violet": "#6D28D9",
    "lilac": "#7C3AED",
    "mint": "#059669",
}

LANG_COLORS = {
    "TypeScript": "#5A8BFF",
    "JavaScript": "#62E6FF",
    "Python": "#9A7BFF",
    "Java": "#C4B5FD",
    "Kotlin": "#A7F3D0",
    "HTML": "#7DD3FC",
    "CSS": "#818CF8",
    "Dart": "#38BDF8",
    "C++": "#93C5FD",
    "C": "#64748B",
    "Shell": "#6EE7B7",
    "Other": "#64748B",
}

DATA_DIR = os.environ.get("ANALYTICS_DATA_DIR", os.path.join("assets", "neural-spatial", "analytics"))
CACHE_PATH = os.path.join(DATA_DIR, "github_stats.json")


def load_stats() -> Dict[str, Any]:
    with open(CACHE_PATH, encoding="utf-8") as f:
        return json.load(f)


def esc(s: object) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_card(w: int, h: int, slug: str, title: str, desc: str, defs: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-labelledby="{slug}-t {slug}-d">\n'
        f'  <title id="{slug}-t">{esc(title)}</title>\n'
        f'  <desc id="{slug}-d">{esc(desc)}</desc>\n'
        f"  <defs>\n{defs}\n  </defs>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def fmt_num(val: Any) -> str:
    if val is None:
        return "N/A"
    if isinstance(val, int):
        return f"{val:,}"
    return str(val)


def fmt_date_short(iso: Any) -> str:
    if not iso:
        return "—"
    try:
        import datetime as dt
        d = dt.date.fromisoformat(str(iso)[:10])
        return d.strftime("%b %d, %Y")
    except Exception:
        return str(iso)


def write_out(filename: str, content: str) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"[OK] Wrote {path} ({len(content.encode('utf-8'))} B)")
