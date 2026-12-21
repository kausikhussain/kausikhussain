"""build_preview.py — Generates self-contained preview/index.html for multi-viewport/theme QA."""

from __future__ import annotations

import os
import re
import markdown

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PREV_DIR = os.path.join(REPO, "preview")
os.makedirs(PREV_DIR, exist_ok=True)


def main() -> None:
    md = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
    body_raw = markdown.markdown(md, extensions=["tables", "fenced_code"])
    # Make relative paths resolve from preview/ -> ../
    body_raw = body_raw.replace('src="./', 'src="../').replace('srcset="./', 'srcset="../').replace('href="./', 'href="../')

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Neural Viewport — Self-Contained QA Preview</title>
<style>
  :root {{ --bg:#0d1117; --fg:#e6edf3; --bd:#30363d; --alt:#161b22; --link:#62D9FF; --w:960px; }}
  body.light {{ --bg:#ffffff; --fg:#1f2328; --bd:#d0d7de; --alt:#f6f8fa; --link:#0969da; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; font-size:15px; line-height:1.55; overflow-x:hidden; }}
  .bar {{ position:sticky; top:0; z-index:10; padding:10px 16px; background:#090C15; border-bottom:1px solid #26304A; display:flex; gap:8px; flex-wrap:wrap; align-items:center; font-family:'JetBrains Mono',Consolas,monospace; font-size:11px; color:#AEB8CE; }}
  .bar button {{ background:#151A29; color:#F4F6FF; border:1px solid #26304A; border-radius:6px; padding:5px 9px; cursor:pointer; font-size:11px; }}
  .bar button.on {{ border-color:#62D9FF; color:#62D9FF; }}
  .frame {{ max-width:var(--w); width:100%; margin:0 auto; padding:24px 16px 48px; overflow-x:hidden; }}
  img {{ max-width:100%; height:auto; vertical-align:middle; }}
  picture {{ display:block; max-width:100%; }}
  a > picture {{ display:inline-block; max-width:100%; }}
  td picture, td a > picture {{ display:block; width:100%; }}
  table {{ border-collapse:collapse; width:100%; table-layout:fixed; margin:12px 0; }}
  th, td {{ border:1px solid var(--bd); padding:8px; text-align:left; vertical-align:top; font-size:13px; min-width:0; word-wrap:break-word; }}
  td[align="center"] {{ text-align:center; border:none; padding:6px; background:transparent !important; }}
  tr:nth-child(2n) td {{ background:var(--alt); }}
  pre {{ background:var(--alt); border:1px solid var(--bd); border-radius:8px; padding:12px; max-width:100%; overflow-x:auto; font-size:11.5px; line-height:1.45; }}
  code {{ background:var(--alt); padding:1px 5px; border-radius:4px; font-family:ui-monospace,Consolas,monospace; font-size:88%; }}
  pre code {{ background:none; padding:0; white-space:pre; }}
  blockquote {{ margin:14px 0; padding:0 1em; border-left:3px solid var(--bd); color:#AEB8CE; }}
  body.light blockquote {{ color:#57606a; }}
  a {{ color:var(--link); text-decoration:none; }}
  sub {{ font-size:11.5px; color:#AEB8CE; }}
  body.light sub {{ color:#57606a; }}
  .noimg img {{ display:none; }}
  .noimg picture::after {{ content: attr(data-alt); display:inline-block; border:1px dashed var(--bd); padding:6px 10px; font-size:11px; }}
  .note {{ background:#151A29; color:#AEB8CE; border:1px solid #26304A; border-radius:8px; padding:10px 14px; font-size:12px; margin-bottom:18px; }}
  body.mobile table, body.mobile tbody, body.mobile tr, body.mobile td {{ display:block; width:100% !important; }}
  body.mobile td {{ border-left:none; border-right:none; }}
  @media (max-width:600px) {{
    table, tbody, tr, td {{ display:block; width:100% !important; }}
    td {{ border-left:none; border-right:none; }}
    .frame {{ padding:16px 10px 36px; }}
  }}
</style>
</head>
<body>
<div class="bar">
  <strong>NV PREVIEW</strong>
  <button onclick="setW('960px',this)" class="on">Desktop 960</button>
  <button onclick="setW('840px',this)">Desktop 840</button>
  <button onclick="setW('430px',this)">Phone 430</button>
  <button onclick="setW('375px',this)">Phone 375</button>
  <button onclick="setW('320px',this)">Phone 320</button>
  <button onclick="toggleTheme(this)">Light / Dark</button>
  <button onclick="toggleReduced(this)">Reduced Motion</button>
  <button onclick="toggleNoImg(this)">Images Off</button>
</div>
<div class="frame" id="wrap">
  <div class="note"><strong>Local Preview Notice:</strong> GitHub renders Markdown slightly differently (e.g., strips custom CSS, enforces <code>prefers-color-scheme</code> via Camo proxy, and auto-collapses <code>&lt;details&gt;</code>). Use this switcher to audit widths, themes, reduced-motion still, and text-only accessibility.</div>
  <div id="content">{body_raw}</div>
</div>
<script>
let isLight = false, reduced = false;
function swap(sel, from, to) {{
  document.querySelectorAll(sel).forEach(el => {{
    ['src','srcset'].forEach(a => {{
      const v = el.getAttribute(a);
      if (v && v.includes(from)) el.setAttribute(a, v.replaceAll(from, to));
    }});
  }});
}}
function setW(w, btn) {{
  document.documentElement.style.setProperty('--w', w);
  document.querySelectorAll('.bar button').forEach(b => {{ if (b.textContent.includes('Desktop')||b.textContent.includes('Phone')) b.classList.remove('on'); }});
  btn.classList.add('on');
  const isMob = parseInt(w) <= 460;
  document.body.classList.toggle('mobile', isMob);
  if (isMob) {{ swap('img,source', 'hero-desktop-still-', 'hero-mobile-'); swap('img,source', 'hero-desktop-', 'hero-mobile-'); }}
  else {{ swap('img,source', 'hero-mobile-', reduced ? 'hero-desktop-still-' : 'hero-desktop-'); }}
}}
function toggleTheme(btn) {{
  isLight = !isLight;
  document.body.classList.toggle('light', isLight);
  btn.classList.toggle('on', isLight);
  if (isLight) swap('img,source', '-dark.svg', '-light.svg');
  else swap('img,source', '-light.svg', '-dark.svg');
}}
function toggleReduced(btn) {{
  reduced = !reduced;
  btn.classList.toggle('on', reduced);
  if (reduced) swap('img,source', 'hero-desktop-dark.svg', 'hero-desktop-still-dark.svg'), swap('img,source', 'hero-desktop-light.svg', 'hero-desktop-still-light.svg');
  else swap('img,source', 'hero-desktop-still-', 'hero-desktop-');
}}
function toggleNoImg(btn) {{
  document.body.classList.toggle('noimg');
  btn.classList.toggle('on');
}}
document.querySelectorAll('picture').forEach(pic => {{
  const im = pic.querySelector('img');
  if (im) pic.setAttribute('data-alt', im.getAttribute('alt') || 'image');
}});
</script>
</body>
</html>"""
    out = os.path.join(PREV_DIR, "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"[OK] Built {out} ({len(html.encode('utf-8'))} B)")


if __name__ == "__main__":
    main()
