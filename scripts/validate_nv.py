"""validate_nv.py — Full validator for Neural Viewport assets, README, payload, and workflows."""

from __future__ import annotations

import json
import os
import re
from collections import Counter
import yaml
from lxml import etree

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NV = os.path.join(REPO, "assets", "neural-viewport")


def gh_slug(h: str) -> str:
    return re.sub(r"[^\w\s-]", "", h.strip().lower(), flags=re.UNICODE).replace(" ", "-")


def main() -> int:
    errs = []
    svg_count = 0
    total_bytes = 0
    for root, _, files in os.walk(NV):
        for fn in sorted(files):
            if not fn.endswith(".svg"):
                continue
            svg_count += 1
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, REPO)
            raw = open(fp, "rb").read()
            total_bytes += len(raw)
            try:
                tree = etree.fromstring(raw)
            except Exception as e:
                errs.append(f"{rel}: XML error: {e}")
                continue
            for attr in ("viewBox", "width", "height"):
                if not tree.get(attr):
                    errs.append(f"{rel}: missing {attr}")
            txt = raw.decode("utf-8", errors="replace")
            if "<title" not in txt or "<desc" not in txt:
                errs.append(f"{rel}: missing title/desc")
            for bad in ("<script", "<foreignObject", "<iframe", "onload="):
                if bad in txt:
                    errs.append(f"{rel}: disallowed '{bad}'")
            ids = tree.xpath("//@id")
            dups = [k for k, v in Counter(ids).items() if v > 1]
            if dups:
                errs.append(f"{rel}: duplicate IDs {dups}")

    md = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
    refs = sorted(set(re.findall(r'(?:src|srcset|href)="(\./[^"#]+)"', md)))
    for ref in refs:
        if not os.path.exists(os.path.normpath(os.path.join(REPO, ref))):
            errs.append(f"README missing local ref: {ref}")

    # Measure single-theme (dark) initial README media payload
    media_dark = sorted(set(re.findall(r'src="(\./assets/neural-viewport/[^"]+)"', md)))
    single_theme_bytes = sum(os.path.getsize(os.path.normpath(os.path.join(REPO, m))) for m in media_dark if os.path.exists(os.path.normpath(os.path.join(REPO, m))))
    if single_theme_bytes > 5 * 1024 * 1024:
        errs.append(f"Dark theme payload exceeds 5 MB: {single_theme_bytes}")

    headings = re.findall(r"^#{1,6}\s+(.+)$", md, re.M)
    ids = re.findall(r'<a\s+(?:id|name)="([^"]+)"', md)
    valid = {gh_slug(h) for h in headings} | set(ids)
    anchors = re.findall(r'href="#([^"]+)"', md)
    for a in anchors:
        if a not in valid:
            errs.append(f"Broken anchor: #{a}")

    # Validate manifest JSON
    man = json.load(open(os.path.join(REPO, "data", "projects.json"), encoding="utf-8"))
    if len(man["projects"]) != 10:
        errs.append(f"Expected 10 manifest projects, got {len(man['projects'])}")

    # Validate workflows YAML
    for wf in ["snake.yml", "profile-analytics.yml", "validate-profile.yml", "neural-viewport-stats.yml"]:
        p = os.path.join(REPO, ".github", "workflows", wf)
        yaml.safe_load(open(p, encoding="utf-8"))

    print(f"Validated {svg_count} SVGs ({total_bytes/1024:.1f} KB all themes) | Single-theme README payload: {single_theme_bytes/1024:.1f} KB (< 5120 KB)")
    print(f"Local refs: {len(refs)} | Internal anchors: {len(anchors)} | Manifest projects: {len(man['projects'])} | Workflows: 4 YAML OK")
    for e in errs:
        print("  [ERR]", e)
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
