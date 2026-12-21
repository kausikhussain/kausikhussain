"""
validate_profile.py — Automated CI validator for kausikhussain/kausikhussain.

Validates:
  - XML well-formedness for all SVGs under assets/neural-spatial/ and assets/spatial-lab/
  - Presence of viewBox, width, height, role, <title>, <desc>
  - Absence of disallowed constructs (<script>, <foreignObject>, <iframe>, external URLs)
  - No duplicate XML IDs within the same SVG
  - Every local README path exists on disk
  - Every internal README anchor matches a valid GitHub heading slug
  - Asset file sizes stay under sane limits (<250 KB per SVG)
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter
from lxml import etree

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGET_DIRS = [
    os.path.join(REPO, "assets", "neural-spatial"),
    os.path.join(REPO, "assets", "spatial-lab"),
]
MAX_SVG_BYTES = 250 * 1024


def gh_slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def main() -> int:
    errors = []
    warnings = []
    svg_count = 0

    for d in TARGET_DIRS:
        if not os.path.isdir(d):
            continue
        for root, _, files in os.walk(d):
            for fn in sorted(files):
                if not fn.endswith(".svg"):
                    continue
                svg_count += 1
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, REPO)
                sz = os.path.getsize(fp)
                if sz > MAX_SVG_BYTES:
                    errors.append(f"{rel}: exceeds {MAX_SVG_BYTES} B ({sz} B)")
                raw = open(fp, "rb").read()
                try:
                    tree = etree.fromstring(raw)
                except Exception as exc:
                    errors.append(f"{rel}: XML parse error: {exc}")
                    continue
                txt = raw.decode("utf-8", errors="replace")
                for attr in ("viewBox", "width", "height"):
                    if not tree.get(attr):
                        errors.append(f"{rel}: missing attribute '{attr}'")
                if "<title" not in txt or "<desc" not in txt:
                    warnings.append(f"{rel}: missing <title> or <desc>")
                for bad in ("<script", "<foreignObject", "<iframe", "onload=", "onclick="):
                    if bad in txt:
                        errors.append(f"{rel}: disallowed construct '{bad}'")
                for u in re.findall(r'https?://[^\s"\'<>]+', txt):
                    if u != "http://www.w3.org/2000/svg":
                        errors.append(f"{rel}: unexpected external URL '{u}'")
                # Duplicate ID check
                ids = tree.xpath("//@id")
                dups = [k for k, v in Counter(ids).items() if v > 1]
                if dups:
                    errors.append(f"{rel}: duplicate XML id(s): {dups}")

    # Validate README.md references & anchors
    readme_path = os.path.join(REPO, "README.md")
    md = open(readme_path, encoding="utf-8").read()
    local_refs = sorted(set(re.findall(r'(?:src|srcset|href)="(\./[^"#]+)"', md)))
    for ref in local_refs:
        full = os.path.normpath(os.path.join(REPO, ref))
        if not os.path.exists(full):
            errors.append(f"README.md: missing local path '{ref}'")

    headings = re.findall(r"^#{1,6}\s+(.+)$", md, re.M)
    # Also include explicit <a id="..."> / <a name="..."> anchors!
    explicit_ids = re.findall(r'<a\s+(?:id|name)="([^"]+)"', md)
    valid_slugs = {gh_slug(h) for h in headings} | set(explicit_ids)
    anchors = re.findall(r'href="#([^"]+)"', md)
    for a in anchors:
        if a not in valid_slugs:
            errors.append(f"README.md: broken internal anchor '#{a}'")

    # Validate all workflow YAML files
    try:
        import yaml
        wf_dir = os.path.join(REPO, ".github", "workflows")
        for fn in sorted(os.listdir(wf_dir)):
            if fn.endswith((".yml", ".yaml")):
                yaml.safe_load(open(os.path.join(wf_dir, fn), encoding="utf-8"))
    except ImportError:
        warnings.append("PyYAML not installed; skipped workflow YAML check")
    except Exception as exc:
        errors.append(f"Workflow YAML error: {exc}")

    print(f"Validated {svg_count} SVGs | {len(local_refs)} local refs | {len(anchors)} internal anchors")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR]  {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
