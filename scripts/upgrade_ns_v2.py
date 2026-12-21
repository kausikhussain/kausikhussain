"""
upgrade_ns_v2.py — Surgical, reproducible upgrade of assets/neural-spatial/
keeping the existing Neural × Spatial workstation visual identity while:
  1. Replacing fake ONLINE/ACTIVE hero pills with RENDER ENGINE / 01,
     NEURAL CORE / 02, INTERACTION LAYER / 03 + subtle SMIL orbital dots.
  2. Adding nav-systems-{dark,light}.svg, prompt-systems.svg, prompt-milestones.svg,
     and footer-light.svg (plus subtle SMIL pulses on footer.svg).
  3. Fixing ai-spatial-convergence.svg dangling bottom wire + adding signal pulses.
  4. Adding subtle SMIL flow pulses to neural-pipeline.svg & spatial-architecture.svg.
  5. Fixing active-research.svg typos ("Page citations & eval", "asset budgets & fallbacks").
  6. Upgrading render-monitor.svg, render-htop.svg, project-monitor.svg, engineering-log.svg
     to include verified flagships Ecliptara & RaceCraft (and TechNova-S3 prototype note).
  7. Adding bespoke animated card-ecliptara.svg & card-racecraft.svg (10 custom cards total!)
     and adding a subtle floating suite pulse to card-vertera.svg.
  8. Adding custom vector icons to engineering-principles.svg & cluster glyphs to capability-map.svg.
  9. Generating custom milestones.svg (SIH 2025 National Finalist + B.Tech CSE SIT Sambalpur '27).
"""

from __future__ import annotations

import os
import re

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NS = os.path.join(REPO, "assets", "neural-spatial")

FD = "'Space Grotesk', 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FB = "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FM = "'JetBrains Mono', 'Cascadia Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def read(name: str) -> str:
    return open(os.path.join(NS, name), encoding="utf-8").read()


def write(name: str, content: str) -> None:
    p = os.path.join(NS, name)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"  [OK] {name:36s} {len(content.encode('utf-8')):7d} B")


def upgrade_heroes() -> None:
    for mode, c_cy, c_vi, c_mi in [
        ("dark", "#61E7FF", "#9B83FF", "#9EF0D0"),
        ("light", "#0284C7", "#6D28D9", "#059669"),
    ]:
        s = read(f"hero-{mode}.svg")
        # 1. Replace fake ONLINE / ACTIVE operational labels with honest editorial identifiers
        s = s.replace(">SPATIAL ENGINE<", ">RENDER ENGINE<").replace(">ONLINE</text>\n  </g>\n  <g transform=\"translate(284", ">/ 01</text>\n  </g>\n  <g transform=\"translate(284")
        s = s.replace(">INFERENCE ENGINE<", ">NEURAL CORE<").replace(">ONLINE</text>\n  </g>\n  <g transform=\"translate(58, 366)", ">/ 02</text>\n  </g>\n  <g transform=\"translate(58, 366)")
        s = s.replace(">COMPUTATIONAL SYSTEMS<", ">INTERACTION LAYER<").replace(">ACTIVE</text>", ">/ 03</text>")

        # 2. Add subtle SMIL orbital dots gliding on the existing 154px & 172px rings centered at (928, 224)
        #    (Avoid duplicating if re-run!)
        if "ns-orb-dots" not in s:
            orb_dots = (
                f'  <g id="ns-orb-dots-{mode}" transform="translate(928,224)">\n'
                f'    <g><circle cx="154" cy="0" r="3.2" fill="{c_cy}" fill-opacity="0.9"/>'
                f'<circle cx="154" cy="0" r="7.5" fill="{c_cy}" fill-opacity="0.22"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/></g>\n'
                f'    <g><circle cx="-172" cy="0" r="2.8" fill="{c_vi}" fill-opacity="0.88"/>'
                f'<circle cx="-172" cy="0" r="6.8" fill="{c_vi}" fill-opacity="0.20"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="26s" repeatCount="indefinite"/></g>\n'
                f'    <g><circle cx="0" cy="-154" r="2.4" fill="{c_mi}" fill-opacity="0.85"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="22s" repeatCount="indefinite"/></g>\n'
                f'  </g>\n'
            )
            s = s.replace('  <line x1="760.1" y1="237.4"', orb_dots + '  <line x1="760.1" y1="237.4"')
        write(f"hero-{mode}.svg", s)


def build_nav_systems() -> None:
    for mode, bg0, bg1, bd, fg, ac in [
        ("dark", "#0E1626", "#161D31", "#22304D", "#F2F6FF", "#9EF0D0"),
        ("light", "#FFFFFF", "#ECF2FA", "#D1DCEB", "#0B1325", "#059669"),
    ]:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 136 40" width="136" height="40" role="img" aria-labelledby="nav-systems-{mode}-t nav-systems-{mode}-d">
  <title id="nav-systems-{mode}-t">Systems</title>
  <desc id="nav-systems-{mode}-d">Navigate to Project Computation Systems and Monitors section.</desc>
  <defs>
    <linearGradient id="nv-systems-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg0}"/><stop offset="100%" stop-color="{bg1}"/>
    </linearGradient>
  </defs>
  <path d="M 8 0.7 L 135.3 0.7 L 135.3 32 L 128 39.3 L 0.7 39.3 L 0.7 8 Z" fill="url(#nv-systems-{mode})" stroke="{bd}" stroke-width="1.1"/>
  <rect x="12" y="37.4" width="112" height="1.6" rx="0.8" fill="{ac}" fill-opacity="0.72"/>
  <g transform="translate(12, 13)">
    <rect x="1" y="2" width="12" height="3.2" rx="0.8" fill="none" stroke="{ac}" stroke-width="1.2"/>
    <rect x="1" y="7" width="12" height="3.2" rx="0.8" fill="none" stroke="{ac}" stroke-width="1.2"/>
    <circle cx="3.2" cy="3.6" r="0.7" fill="{ac}"/>
    <circle cx="3.2" cy="8.6" r="0.7" fill="{ac}"/>
  </g>
  <text x="33" y="24" font-family="{FB}" font-size="11.6" font-weight="600" fill="{fg}">Systems</text>
</svg>
"""
        write(f"nav-systems-{mode}.svg", svg)


def build_prompt(name: str, num: str, eyebrow: str, title: str, right: str, col: str) -> None:
    slug = name.replace(".svg", "")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 62" width="1200" height="62" role="img" aria-labelledby="{slug}-t {slug}-d">
  <title id="{slug}-t">{num} — {title}</title>
  <desc id="{slug}-d">Section header: {title} ({eyebrow}).</desc>
  <defs>
    <linearGradient id="pm-bg-{slug}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#17233B"/><stop offset="55%" stop-color="#0B1220"/><stop offset="100%" stop-color="#070B14"/>
    </linearGradient>
    <linearGradient id="pm-ln-{slug}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.95"/><stop offset="42%" stop-color="{col}" stop-opacity="0.25"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M 10 0.75 L 1199.25 0.75 L 1199.25 52 L 1190 61.25 L 0.75 61.25 L 0.75 10 Z" fill="url(#pm-bg-{slug})" stroke="#22304D" stroke-width="1.1"/>
  <rect x="0.75" y="10" width="3.5" height="42" rx="1.75" fill="{col}"/>
  <polygon points="34,15 48,23 48,39 34,47 20,39 20,23" fill="#0B1220" stroke="{col}" stroke-width="1.2"/>
  <text x="34" y="34.5" font-family="{FM}" font-size="10.2" font-weight="700" fill="{col}" text-anchor="middle">{num}</text>
  <text x="64" y="26" font-family="{FM}" font-size="9" font-weight="600" fill="{col}" letter-spacing="1.6">{eyebrow}</text>
  <text x="64" y="46" font-family="{FD}" font-size="19" font-weight="700" fill="#F2F6FF" letter-spacing="0.8">{title}</text>
  <rect x="64" y="60.2" width="580" height="1.5" fill="url(#pm-ln-{slug})"/>
  <circle cx="1172" cy="31" r="3" fill="{col}"/>
  <text x="1158" y="34.5" font-family="{FM}" font-size="9.5" fill="#93A2BF" text-anchor="end" letter-spacing="1.3">{right}</text>
</svg>
"""
    write(name, svg)


def upgrade_convergence_and_pipelines() -> None:
    # 1. Fix dangling HUMAN UI dashed line in ai-spatial-convergence.svg + add traveling pulses!
    s = read("ai-spatial-convergence.svg")
    s = s.replace(
        '<path d="M 850 280 C 910 280, 926 226, 972 226" fill="none" stroke="#A7F3D0" stroke-width="1.2" stroke-dasharray="4,4"/>',
        '<path d="M 850 280 C 920 280, 956 238, 1012 230" fill="none" stroke="#9EF0D0" stroke-width="1.3" stroke-dasharray="4,4"/>\n  <circle cx="1012" cy="230" r="3.2" fill="#9EF0D0"/>',
    )
    if "cv-pulses" not in s:
        pulses = """  <g id="cv-pulses">
    <circle r="3" fill="#9B83FF"><animateMotion dur="4.2s" repeatCount="indefinite" path="M 232 178 C 288 178, 294 94, 350 94"/></circle>
    <circle r="2.8" fill="#5B8DFF"><animateMotion dur="4.8s" begin="0.8s" repeatCount="indefinite" path="M 232 234 C 288 234, 300 156, 350 156"/></circle>
    <circle r="3" fill="#61E7FF"><animateMotion dur="4.0s" begin="0.4s" repeatCount="indefinite" path="M 850 218 C 900 218, 906 184, 944 184"/></circle>
    <circle r="2.8" fill="#9EF0D0"><animateMotion dur="4.6s" begin="1.2s" repeatCount="indefinite" path="M 850 280 C 920 280, 956 238, 1012 230"/></circle>
  </g>
"""
        s = s.replace("</g>\n<rect x=\"0.75\"", pulses + "</g>\n<rect x=\"0.75\"")
    write("ai-spatial-convergence.svg", s)

    # 2. Subtle flowing signal pulse in neural-pipeline.svg
    np = read("neural-pipeline.svg")
    if "np-flow-pulse" not in np:
        np_p = '  <g id="np-flow-pulse"><circle r="3" fill="#61E7FF" fill-opacity="0.88"><animateMotion dur="6.5s" repeatCount="indefinite" path="M 198 156 L 1021 156"/></circle><circle r="6" fill="#9B83FF" fill-opacity="0.22"><animateMotion dur="6.5s" repeatCount="indefinite" path="M 198 156 L 1021 156"/></circle></g>\n'
        np = np.replace('  <rect x="238" y="246"', np_p + '  <rect x="238" y="246"')
    write("neural-pipeline.svg", np)

    # 3. Subtle signal pulse along Dual Engine convergence arcs in spatial-architecture.svg
    sa = read("spatial-architecture.svg")
    if "sa-flow-pulse" not in sa:
        sa_p = (
            '  <g id="sa-flow-pulse">\n'
            '    <circle r="2.8" fill="#61E7FF"><animateMotion dur="4.4s" repeatCount="indefinite" path="M 345 204 C 430 204, 445 224, 524 224"/></circle>\n'
            '    <circle r="2.8" fill="#9B83FF"><animateMotion dur="4.4s" begin="1.1s" repeatCount="indefinite" path="M 855 204 C 770 204, 755 224, 676 224"/></circle>\n'
            '    <circle r="2.6" fill="#9EF0D0"><animateMotion dur="5.2s" begin="0.6s" repeatCount="indefinite" path="M 345 360 C 430 360, 445 224, 524 224"/></circle>\n'
            '    <circle r="2.6" fill="#9EF0D0"><animateMotion dur="5.2s" begin="2.0s" repeatCount="indefinite" path="M 855 360 C 770 360, 755 224, 676 224"/></circle>\n'
            '  </g>\n'
        )
        sa = sa.replace('  <g transform="translate(600,224)">', sa_p + '  <g transform="translate(600,224)">')
    write("spatial-architecture.svg", sa)


def fix_active_research() -> None:
    s = read("active-research.svg")
    s = s.replace("Page citations, &amp; eval", "Page citations &amp; eval")
    s = s.replace("GLSL shaders, .glb &amp;", "GLSL shaders, .glb")
    s = s.replace("budgets fallbacks", "asset budgets &amp; fallbacks")
    write("active-research.svg", s)


def upgrade_render_monitor() -> None:
    s = read("render-monitor.svg")
    # Replace the 4-row 3D REPOSITORIES box (x=922, y=86..222) with 6 compact verified builds!
    old_block_start = s.find('<rect x="922" y="86"')
    if old_block_start == -1:
        old_block_start = s.find('<text x="932" y="103"')
        if old_block_start != -1:
            old_block_start = s.rfind("<rect", 0, old_block_start)
    old_block_end = s.find('<rect x="24" y="266"')
    if old_block_start != -1 and old_block_end != -1:
        repos = [
            ("VERON", "R3F · Three.js · GSAP", "#61E7FF"),
            ("VERTERA", "R3F · CameraRig · GLB", "#5B8DFF"),
            ("Ecliptara", "Three.js r164 · SGP4", "#61E7FF"),
            ("RaceCraft", "Next.js 16 · E2E", "#9EF0D0"),
            ("RoyalEnfield", "Procedural · Idle WebGL", "#C8B7FF"),
            ("DriftX", "GSAP Flip · Lenis", "#9B83FF"),
        ]
        rows = []
        for i, (nm, st, col) in enumerate(repos):
            yy = 82 + i * 26
            rows.append(
                f'  <rect x="922" y="{yy}" width="238" height="22" rx="5" fill="#17233B" stroke="#1E2C47" stroke-width="0.75"/>\n'
                f'  <text x="932" y="{yy+14.5}" font-family="{FM}" font-size="9.4" font-weight="700" fill="{col}">{nm}</text>\n'
                f'  <text x="1150" y="{yy+14.5}" font-family="{FM}" font-size="7.8" fill="#93A2BF" text-anchor="end">{st}</text>\n'
            )
        s = s[:old_block_start] + "".join(rows) + "  " + s[old_block_end:]
        write("render-monitor.svg", s)
    else:
        print("  [SKIP] render-monitor.svg block markers not matched")


def build_extra_cards() -> None:
    # 09 · Ecliptara (590 x 212 matching existing card-vertera/royalenfield/driftx/diugmt!)
    ec = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 212" width="590" height="212" role="img" aria-labelledby="card-ecliptara-t card-ecliptara-d">
  <title id="card-ecliptara-t">Ecliptara — Orbital 3D Observatory</title>
  <desc id="card-ecliptara-d">Ecliptara Observatory: zero-bundler Three.js r164 orbital tracker with NASA NeoWs/APOD APIs and CelesTrak SGP4 (8/8 passing Node tests).</desc>
  <defs>
    <linearGradient id="sp-ec-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B14"/><stop offset="100%" stop-color="#111B30"/>
    </linearGradient>
    <radialGradient id="sp-ec-gl" cx="84%" cy="50%" r="44%">
      <stop offset="0%" stop-color="#61E7FF" stop-opacity="0.16"/><stop offset="100%" stop-color="#61E7FF" stop-opacity="0"/>
    </radialGradient>
    <pattern id="sp-ec-gr" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#1B2844" stroke-width="0.5" stroke-opacity="0.48"/>
    </pattern>
    <clipPath id="sp-ec-cl"><rect width="590" height="212" rx="14"/></clipPath>
  </defs>
<g clip-path="url(#sp-ec-cl)">
  <rect width="590" height="212" fill="url(#sp-ec-bg)"/>
  <rect width="590" height="212" fill="url(#sp-ec-gr)"/>
  <rect width="590" height="212" fill="url(#sp-ec-gl)"/>
  <rect x="0" y="24" width="3.2" height="164" rx="1.6" fill="#61E7FF"/>
  <line x1="398" y1="22" x2="398" y2="190" stroke="#1A2540" stroke-dasharray="3,5"/>
  <text x="26" y="38" font-family="{FM}" font-size="9.2" font-weight="700" fill="#61E7FF" letter-spacing="1.4">09  &#183;  ORBITAL 3D</text>
  <text x="26" y="76" font-family="{FD}" font-size="22" font-weight="700" fill="#F2F6FF">Ecliptara</text>
  <text x="26" y="108" font-family="{FB}" font-size="12.2" fill="#CBD5E1">Zero-bundler Three.js orbital observatory integrating</text>
  <text x="26" y="128" font-family="{FB}" font-size="12.2" fill="#CBD5E1">NASA NeoWs/APOD &amp; CelesTrak SGP4 (8/8 tests).</text>
  <line x1="26" y1="158" x2="378" y2="158" stroke="#1A2540" stroke-width="0.8"/>
  <text x="26" y="182" font-family="{FM}" font-size="9.2" fill="#61E7FF">ES2024 · Three.js r164 · SGP4 · NASA</text>
  <!-- Orbital Earth + animated satellite -->
  <circle cx="494" cy="106" r="29" fill="#5B8DFF" fill-opacity="0.18" stroke="#61E7FF" stroke-width="1.2"/>
  <path d="M 472 86 A 29 29 0 0 1 516 126" fill="#9B83FF" fill-opacity="0.22"/>
  <ellipse cx="494" cy="106" rx="70" ry="20" transform="rotate(-18 494 106)" fill="none" stroke="#93A2BF" stroke-opacity="0.45" stroke-dasharray="3,4"/>
  <ellipse cx="494" cy="106" rx="52" ry="38" transform="rotate(24 494 106)" fill="none" stroke="#61E7FF" stroke-opacity="0.22" stroke-dasharray="2,5"/>
  <circle r="4" fill="#9EF0D0"><animateMotion dur="7s" repeatCount="indefinite" path="M 427,128 A 70 20 -18 1 1 561,84 A 70 20 -18 1 1 427,128"/></circle>
</g>
<rect x="0.75" y="0.75" width="588.5" height="210.5" rx="13.5" fill="none" stroke="#22304D" stroke-width="1.1"/>
</svg>
"""
    write("card-ecliptara.svg", ec)

    # 10 · RaceCraft (590 x 212)
    rc = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 212" width="590" height="212" role="img" aria-labelledby="card-racecraft-t card-racecraft-d">
  <title id="card-racecraft-t">RaceCraft — KTM Bikeville 3D Showroom</title>
  <desc id="card-racecraft-d">RaceCraft: Next.js 16 and Three.js 3D motorcycle showroom with GSAP ScrollTrigger chapters, Lenis smooth scroll, and Playwright E2E tests.</desc>
  <defs>
    <linearGradient id="sp-rc-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B14"/><stop offset="100%" stop-color="#111B30"/>
    </linearGradient>
    <radialGradient id="sp-rc-gl" cx="84%" cy="50%" r="44%">
      <stop offset="0%" stop-color="#9EF0D0" stop-opacity="0.14"/><stop offset="100%" stop-color="#9EF0D0" stop-opacity="0"/>
    </radialGradient>
    <pattern id="sp-rc-gr" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#1B2844" stroke-width="0.5" stroke-opacity="0.48"/>
    </pattern>
    <clipPath id="sp-rc-cl"><rect width="590" height="212" rx="14"/></clipPath>
  </defs>
<g clip-path="url(#sp-rc-cl)">
  <rect width="590" height="212" fill="url(#sp-rc-bg)"/>
  <rect width="590" height="212" fill="url(#sp-rc-gr)"/>
  <rect width="590" height="212" fill="url(#sp-rc-gl)"/>
  <rect x="0" y="24" width="3.2" height="164" rx="1.6" fill="#9EF0D0"/>
  <line x1="398" y1="22" x2="398" y2="190" stroke="#1A2540" stroke-dasharray="3,5"/>
  <text x="26" y="38" font-family="{FM}" font-size="9.2" font-weight="700" fill="#9EF0D0" letter-spacing="1.4">10  &#183;  3D SHOWROOM</text>
  <text x="26" y="76" font-family="{FD}" font-size="22" font-weight="700" fill="#F2F6FF">RaceCraft</text>
  <text x="26" y="108" font-family="{FB}" font-size="12.2" fill="#CBD5E1">KTM Bikeville 3D showroom stepping from dusk facade</text>
  <text x="26" y="128" font-family="{FB}" font-size="12.2" fill="#CBD5E1">onto a Three.js plinth hall w/ Playwright E2E.</text>
  <line x1="26" y1="158" x2="378" y2="158" stroke="#1A2540" stroke-width="0.8"/>
  <text x="26" y="182" font-family="{FM}" font-size="9.2" fill="#9EF0D0">Next.js 16 · Three.js · GSAP · Playwright</text>
  <!-- Plinth hall + spotlight + procedural bike silhouette -->
  <polygon points="434,132 554,132 572,148 416,148" fill="#0B1220" stroke="#22304D" stroke-width="1"/>
  <polygon points="476,42 512,42 544,132 444,132" fill="#9EF0D0" fill-opacity="0.07"><animate attributeName="opacity" values="0.6;1;0.6" dur="6s" repeatCount="indefinite"/></polygon>
  <circle cx="458" cy="116" r="19" fill="none" stroke="#61E7FF" stroke-width="1.6"/>
  <circle cx="530" cy="116" r="19" fill="none" stroke="#61E7FF" stroke-width="1.6"/>
  <path d="M 458 116 L 484 90 L 514 90 L 530 116 M 484 90 L 494 116 L 530 116" fill="none" stroke="#F2F6FF" stroke-width="1.5" stroke-linejoin="round"/>
  <circle cx="458" cy="116" r="3" fill="#9EF0D0"/><circle cx="530" cy="116" r="3" fill="#9EF0D0"/>
</g>
<rect x="0.75" y="0.75" width="588.5" height="210.5" rx="13.5" fill="none" stroke="#22304D" stroke-width="1.1"/>
</svg>
"""
    write("card-racecraft.svg", rc)

    # Add gentle floating animation to VERTERA top floor polygon
    vt = read("card-vertera.svg")
    if "animateTransform" not in vt:
        vt = vt.replace(
            '<circle cx="493.0" cy="42.079999999999984" r="3.5" fill="#A7F3D0"/>',
            '<circle cx="493.0" cy="42.1" r="3.5" fill="#9EF0D0"><animate attributeName="cy" values="42.1;35.5;42.1" dur="5.5s" repeatCount="indefinite"/></circle>',
        )
        write("card-vertera.svg", vt)


def upgrade_monitors() -> None:
    # 1. project-monitor.svg — expand to 8 verified key builds incl. Ecliptara, RaceCraft, TechNova-S3
    rows = [
        ("VERON", "Original", "LIVE · VERCEL", "#61E7FF"),
        ("JanSehat", "Team Fork", "LIVE · SIH '25", "#9EF0D0"),
        ("DevDocs AI", "Original", "SOURCE · DOCKER", "#5B8DFF"),
        ("Ecliptara", "Original", "LIVE · 8/8 TESTS", "#61E7FF"),
        ("RaceCraft", "Original", "LIVE · E2E", "#9EF0D0"),
        ("VERTERA", "Original", "LIVE · SANDBOX", "#5B8DFF"),
        ("Victus", "Team Fork", "SOURCE · PROTO", "#9B83FF"),
        ("TechNova-S3", "Original", "PROTO · RULES*", "#C8B7FF"),
    ]
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 250" width="590" height="250" role="img" aria-labelledby="project-monitor-t project-monitor-d">
  <title id="project-monitor-t">Project Computation Monitor</title>
  <desc id="project-monitor-d">Ledger of verified public GitHub repositories, origin type, and deployment or prototype status.</desc>
  <defs>
    <linearGradient id="pm-bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#070B14"/><stop offset="100%" stop-color="#111B30"/></linearGradient>
    <radialGradient id="pm-gl" cx="80%" cy="70%" r="45%"><stop offset="0%" stop-color="#5B8DFF" stop-opacity="0.14"/><stop offset="100%" stop-color="#5B8DFF" stop-opacity="0"/></radialGradient>
    <pattern id="pm-gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M 32 0 L 0 0 0 32" fill="none" stroke="#1B2844" stroke-width="0.5" stroke-opacity="0.48"/></pattern>
    <clipPath id="pm-cl"><rect width="590" height="250" rx="14"/></clipPath>
  </defs>
<g clip-path="url(#pm-cl)">
  <rect width="590" height="250" fill="url(#pm-bg)"/><rect width="590" height="250" fill="url(#pm-gr)"/><rect width="590" height="250" fill="url(#pm-gl)"/>
  <text x="24" y="30" font-family="{FM}" font-size="9.6" font-weight="700" fill="#5B8DFF" letter-spacing="1.4">PROJECT MONITOR // VERIFIED REPOS</text>
  <text x="566" y="30" font-family="{FM}" font-size="8.2" fill="#586982" text-anchor="end">HTTP 200 CHECKED</text>
  <line x1="24" y1="42" x2="566" y2="42" stroke="#1A2540"/>"""]
    for i, (nm, orig, st, col) in enumerate(rows):
        y = 66 + i * 22
        out.append(f'  <circle cx="32" cy="{y-3.5}" r="2.6" fill="{col}"/>')
        out.append(f'  <text x="44" y="{y}" font-family="{FM}" font-size="9.8" font-weight="700" fill="#F2F6FF">{nm}</text>')
        out.append(f'  <text x="250" y="{y}" font-family="{FB}" font-size="11" fill="#93A2BF">{orig}</text>')
        out.append(f'  <text x="566" y="{y}" font-family="{FM}" font-size="8.8" font-weight="600" fill="{col}" text-anchor="end">{st}</text>')
    out.append(f'  <text x="24" y="238" font-family="{FM}" font-size="7.8" fill="#586982">*TechNova-S3: rule-based trend prototype (placeholder CV layer)</text>')
    out.append('</g>\n<rect x="0.75" y="0.75" width="588.5" height="248.5" rx="13.5" fill="none" stroke="#22304D" stroke-width="1.1"/>\n</svg>\n')
    write("project-monitor.svg", "\n".join(out))

    # 2. engineering-log.svg — match height 250 & add Ecliptara & RaceCraft!
    logs = [
        ("2026-12", "Built Ecliptara (SGP4) & RaceCraft 3D showroom", "#61E7FF"),
        ("2026-12", "VERTERA & RoyalEnfield 3D web studies", "#5B8DFF"),
        ("2026-11", "Shipped DevDocs AI RAG + pytest evals", "#9B83FF"),
        ("2026-10", "Authored DI-UGMT Wi-Fi localization paper", "#C8B7FF"),
        ("2026-08", "Launched VERON 3D commerce storefront", "#61E7FF"),
        ("2025-12", "SIH 2025 National Finalist — JanSehat (team)", "#9EF0D0"),
        ("2023-08", "Started B.Tech CSE @ SIT Sambalpur", "#93A2BF"),
    ]
    el = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 250" width="590" height="250" role="img" aria-labelledby="engineering-log-t engineering-log-d">
  <title id="engineering-log-t">Engineering Log</title>
  <desc id="engineering-log-d">Chronological verified engineering milestones from 2023 to 2027.</desc>
  <defs>
    <linearGradient id="el-bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#070B14"/><stop offset="100%" stop-color="#111B30"/></linearGradient>
    <radialGradient id="el-gl" cx="20%" cy="70%" r="45%"><stop offset="0%" stop-color="#9EF0D0" stop-opacity="0.14"/><stop offset="100%" stop-color="#9EF0D0" stop-opacity="0"/></radialGradient>
    <pattern id="el-gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M 32 0 L 0 0 0 32" fill="none" stroke="#1B2844" stroke-width="0.5" stroke-opacity="0.48"/></pattern>
    <clipPath id="el-cl"><rect width="590" height="250" rx="14"/></clipPath>
  </defs>
<g clip-path="url(#el-cl)">
  <rect width="590" height="250" fill="url(#el-bg)"/><rect width="590" height="250" fill="url(#el-gr)"/><rect width="590" height="250" fill="url(#el-gl)"/>
  <text x="24" y="30" font-family="{FM}" font-size="9.6" font-weight="700" fill="#9EF0D0" letter-spacing="1.4">ENGINEERING LOG // VERIFIED NOTES</text>
  <text x="566" y="30" font-family="{FM}" font-size="8.2" fill="#586982" text-anchor="end">2023 &#8211; 2027</text>
  <line x1="24" y1="42" x2="566" y2="42" stroke="#1A2540"/>"""]
    for i, (dt_s, msg, col) in enumerate(logs):
        y = 68 + i * 24.5
        el.append(f'  <text x="24" y="{y:.1f}" font-family="{FM}" font-size="9.3" font-weight="700" fill="{col}">{dt_s}</text>')
        el.append(f'  <text x="106" y="{y:.1f}" font-family="{FB}" font-size="11.4" fill="#CBD5E1">{msg.replace("&", "&amp;")}</text>')
    el.append('</g>\n<rect x="0.75" y="0.75" width="588.5" height="248.5" rx="13.5" fill="none" stroke="#22304D" stroke-width="1.1"/>\n</svg>\n')
    write("engineering-log.svg", "\n".join(el))

    # 3. render-htop.svg — include Ecliptara & RaceCraft in Spatial Web label!
    rh = read("render-htop.svg")
    rh = rh.replace("VERON · VERTERA · RE-3D", "VERON · Ecliptara · RaceCraft")
    write("render-htop.svg", rh)


def upgrade_principles_and_capability_icons() -> None:
    # Add crisp bespoke geometric icon inside each of the 5 engineering-principles cards
    ep = read("engineering-principles.svg")
    if "ep-ico-0" not in ep:
        icons = [
            # 01 Spatial cube
            ('<text x="18" y="26" font-family="\'JetBrains Mono\', \'Cascadia Mono\', \'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="9.5" font-weight="700" fill="#62E6FF">01</text>',
             '<g id="ep-ico-0" transform="translate(178,14)" fill="none" stroke="#61E7FF" stroke-width="1.25"><polygon points="10,2 18,6.5 18,15.5 10,20 2,15.5 2,6.5"/><path d="M10,2 L10,11 L18,6.5 M10,11 L2,6.5"/></g>'),
            # 02 Neural node
            ('<text x="18" y="26" font-family="\'JetBrains Mono\', \'Cascadia Mono\', \'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="9.5" font-weight="700" fill="#9A7BFF">02</text>',
             '<g id="ep-ico-1" transform="translate(178,14)" fill="none" stroke="#9B83FF" stroke-width="1.25"><circle cx="4" cy="5" r="2"/><circle cx="16" cy="5" r="2"/><circle cx="10" cy="17" r="2.2"/><path d="M5.6,6.4 L9,15 M14.4,6.4 L11,15 M6,5 L14,5"/></g>'),
            # 03 Performance bolt/gauge
            ('<text x="18" y="26" font-family="\'JetBrains Mono\', \'Cascadia Mono\', \'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="9.5" font-weight="700" fill="#5A8BFF">03</text>',
             '<g id="ep-ico-2" transform="translate(178,14)" fill="none" stroke="#5B8DFF" stroke-width="1.35" stroke-linejoin="round"><polygon points="12,1 4,12 10,12 8,21 16,10 10,10"/></g>'),
            # 04 Clarity grid
            ('<text x="18" y="26" font-family="\'JetBrains Mono\', \'Cascadia Mono\', \'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="9.5" font-weight="700" fill="#C4B5FD">04</text>',
             '<g id="ep-ico-3" transform="translate(178,14)" fill="none" stroke="#C8B7FF" stroke-width="1.2"><rect x="2" y="2" width="6.5" height="6.5" rx="1"/><rect x="11.5" y="2" width="6.5" height="6.5" rx="1"/><rect x="2" y="11.5" width="6.5" height="6.5" rx="1"/><rect x="11.5" y="11.5" width="6.5" height="6.5" rx="1"/></g>'),
            # 05 Craft diamond
            ('<text x="18" y="26" font-family="\'JetBrains Mono\', \'Cascadia Mono\', \'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="9.5" font-weight="700" fill="#A7F3D0">05</text>',
             '<g id="ep-ico-4" transform="translate(178,14)" fill="none" stroke="#9EF0D0" stroke-width="1.25"><polygon points="10,1 19,10 10,19 1,10"/><circle cx="10" cy="10" r="2.2" fill="#9EF0D0"/></g>'),
        ]
        for anchor, ico in icons:
            ep = ep.replace(anchor, anchor + "\n    " + ico)
        write("engineering-principles.svg", ep)

    # Add crisp cluster glyphs at right side of each capability-map cluster header
    cm = read("capability-map.svg")
    if "cm-gly-0" not in cm:
        glyphs = [
            ('SPATIAL WEB &amp; 3D</text>',
             '<g id="cm-gly-0" transform="translate(520,14)" fill="none" stroke="#61E7FF" stroke-width="1.2"><polygon points="9,1 17,5.5 17,14.5 9,19 1,14.5 1,5.5"/><circle cx="9" cy="10" r="1.8" fill="#61E7FF"/></g>'),
            ('AI &amp; MACHINE LEARNING</text>',
             '<g id="cm-gly-1" transform="translate(520,14)" fill="none" stroke="#9B83FF" stroke-width="1.2"><circle cx="3" cy="10" r="2"/><circle cx="9" cy="4" r="2"/><circle cx="9" cy="16" r="2"/><circle cx="15" cy="10" r="2"/><path d="M4.6,8.6 L7.4,5.4 M4.6,11.4 L7.4,14.6 M10.6,5.4 L13.4,8.6 M10.6,14.6 L13.4,11.4"/></g>'),
            ('FULL-STACK ENGINEERING</text>',
             '<g id="cm-gly-2" transform="translate(520,14)" fill="none" stroke="#5B8DFF" stroke-width="1.2"><path d="M2,6 L9,2 L16,6 L9,10 Z M2,10.5 L9,14.5 L16,10.5 M2,15 L9,19 L16,15"/></g>'),
            ('DATA &amp; INFRASTRUCTURE</text>',
             '<g id="cm-gly-3" transform="translate(520,14)" fill="none" stroke="#9EF0D0" stroke-width="1.2"><ellipse cx="9" cy="4.5" rx="7" ry="2.6"/><path d="M2,4.5 L2,14.5 C2,16.5 16,16.5 16,14.5 L16,4.5 M2,9.5 C2,11.5 16,11.5 16,9.5"/></g>'),
        ]
        for anchor, gl in glyphs:
            cm = cm.replace(anchor, anchor + "\n    " + gl)
        write("capability-map.svg", cm)


def build_milestones() -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 184" width="1200" height="184" role="img" aria-labelledby="milestones-t milestones-d">
  <title id="milestones-t">Milestones and Recognition</title>
  <desc id="milestones-d">Verified achievements: Smart India Hackathon 2025 National Finalist (JanSehat team) and B.Tech CSE at Silicon Institute of Technology, Sambalpur (2023-2027).</desc>
  <defs>
    <linearGradient id="ms-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070B14"/><stop offset="100%" stop-color="#111B30"/>
    </linearGradient>
    <radialGradient id="ms-gl1" cx="22%" cy="50%" r="36%">
      <stop offset="0%" stop-color="#9EF0D0" stop-opacity="0.12"/><stop offset="100%" stop-color="#9EF0D0" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ms-gl2" cx="78%" cy="50%" r="36%">
      <stop offset="0%" stop-color="#61E7FF" stop-opacity="0.12"/><stop offset="100%" stop-color="#61E7FF" stop-opacity="0"/>
    </radialGradient>
    <pattern id="ms-gr" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#1B2844" stroke-width="0.5" stroke-opacity="0.48"/>
    </pattern>
    <clipPath id="ms-cl"><rect width="1200" height="184" rx="14"/></clipPath>
  </defs>
<g clip-path="url(#ms-cl)">
  <rect width="1200" height="184" fill="url(#ms-bg)"/>
  <rect width="1200" height="184" fill="url(#ms-gr)"/>
  <rect width="1200" height="184" fill="url(#ms-gl1)"/>
  <rect width="1200" height="184" fill="url(#ms-gl2)"/>

  <!-- Card 1: SIH 2025 National Finalist -->
  <g transform="translate(28,24)">
    <rect width="558" height="136" rx="12" fill="#0B1220" stroke="#22304D" stroke-width="1"/>
    <rect x="0" y="20" width="3.5" height="96" rx="1.75" fill="#9EF0D0"/>
    <g transform="translate(26,38)">
      <polygon points="24,0 44,12 44,36 24,48 4,36 4,12" fill="#17233B" stroke="#9EF0D0" stroke-width="1.3"/>
      <path d="M24,13 L27,21 L35,21 L28.5,26 L31,34 L24,29 L17,34 L19.5,26 L13,21 L21,21 Z" fill="none" stroke="#9EF0D0" stroke-width="1.3" stroke-linejoin="round"/>
    </g>
    <text x="94" y="38" font-family="{FM}" font-size="9" font-weight="700" fill="#9EF0D0" letter-spacing="1.4">NATIONAL FINALIST  &#183;  2025  &#183;  TEAM</text>
    <text x="94" y="66" font-family="{FD}" font-size="19" font-weight="700" fill="#F2F6FF">Smart India Hackathon 2025</text>
    <text x="94" y="92" font-family="{FB}" font-size="12" fill="#93A2BF">Reached national finals with team project JanSehat,</text>
    <text x="94" y="110" font-family="{FB}" font-size="12" fill="#93A2BF">a multilingual AI-assisted telemedicine web platform.</text>
  </g>

  <!-- Card 2: B.Tech CSE SIT Sambalpur -->
  <g transform="translate(614,24)">
    <rect width="558" height="136" rx="12" fill="#0B1220" stroke="#22304D" stroke-width="1"/>
    <rect x="0" y="20" width="3.5" height="96" rx="1.75" fill="#61E7FF"/>
    <g transform="translate(26,38)">
      <polygon points="24,0 44,12 44,36 24,48 4,36 4,12" fill="#17233B" stroke="#61E7FF" stroke-width="1.3"/>
      <polygon points="24,13 38,20 24,27 10,20" fill="none" stroke="#61E7FF" stroke-width="1.3" stroke-linejoin="round"/>
      <path d="M15,23 L15,31 C15,33 33,33 33,31 L33,23" fill="none" stroke="#61E7FF" stroke-width="1.25"/>
    </g>
    <text x="94" y="38" font-family="{FM}" font-size="9" font-weight="700" fill="#61E7FF" letter-spacing="1.4">ACADEMICS  &#183;  2023 &#8211; 2027</text>
    <text x="94" y="66" font-family="{FD}" font-size="19" font-weight="700" fill="#F2F6FF">B.Tech Computer Science &amp; Eng.</text>
    <text x="94" y="92" font-family="{FB}" font-size="12" fill="#93A2BF">Silicon Institute of Technology, Sambalpur.</text>
    <text x="94" y="110" font-family="{FB}" font-size="12" fill="#93A2BF">Focused on 3D web engineering, applied AI &amp; systems.</text>
  </g>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="182.5" rx="13.5" fill="none" stroke="#22304D" stroke-width="1.1"/>
</svg>
"""
    write("milestones.svg", svg)


def upgrade_footers() -> None:
    ft = read("footer.svg")
    if "ft-pulse" not in ft:
        ft_anim = '  <g id="ft-pulse"><circle cx="600" cy="30" r="3" fill="#61E7FF" fill-opacity="0.7"><animate attributeName="opacity" values="0.9;0.25;0.9" dur="3.4s" repeatCount="indefinite"/></circle></g>\n'
        ft = ft.replace("</g>\n<rect x=\"0.75\"", ft_anim + "</g>\n<rect x=\"0.75\"")
        write("footer.svg", ft)

    # Generate light-mode parity footer-light.svg directly from footer.svg tokens!
    fl = (
        ft.replace('id="footer-t"', 'id="footer-light-t"')
        .replace('id="footer-d"', 'id="footer-light-d"')
        .replace('aria-labelledby="footer-t footer-d"', 'aria-labelledby="footer-light-t footer-light-d"')
        .replace('id="ft-bg"', 'id="ftl-bg"').replace("url(#ft-bg)", "url(#ftl-bg)")
        .replace('id="ft-gl"', 'id="ftl-gl"').replace("url(#ft-gl)", "url(#ftl-gl)")
        .replace('id="ft-gr"', 'id="ftl-gr"').replace("url(#ft-gr)", "url(#ftl-gr)")
        .replace('id="ft-cl"', 'id="ftl-cl"').replace("url(#ft-cl)", "url(#ftl-cl)")
        .replace('id="ft-pulse"', 'id="ftl-pulse"')
        .replace("#080D18", "#F6F8FC").replace("#10182A", "#E9F0FA")
        .replace("#1B2844", "#CBD5E1").replace("#22304D", "#CBD5E1")
        .replace("#F4F7FF", "#0B1325").replace("#F2F6FF", "#0B1325")
        .replace("#CBD5E1", "#334155")
        .replace("#C4B5FD", "#6D28D9").replace("#C8B7FF", "#6D28D9")
        .replace("#A7F3D0", "#059669").replace("#9EF0D0", "#059669")
        .replace("#8796B7", "#475569").replace("#93A2BF", "#475569")
        .replace("#5B6B8E", "#64748B")
        .replace("#62E6FF", "#0284C7").replace("#61E7FF", "#0284C7")
        .replace("#9A7BFF", "#6D28D9").replace("#9B83FF", "#6D28D9")
    )
    write("footer-light.svg", fl)


def main() -> None:
    print("Upgrading assets/neural-spatial/ (preserving strong existing artwork)...")
    upgrade_heroes()
    build_nav_systems()
    build_prompt("prompt-systems.svg", "05B", "WORKSTATION // MONITORS", "PROJECT COMPUTATION SYSTEM", "VERIFIED PUBLIC REPOS", "#9EF0D0")
    build_prompt("prompt-milestones.svg", "06B", "TRACK RECORD // RECOGNITION", "MILESTONES &amp; EDUCATION", "2023 – 2027", "#61E7FF")
    upgrade_convergence_and_pipelines()
    fix_active_research()
    upgrade_render_monitor()
    build_extra_cards()
    upgrade_monitors()
    upgrade_principles_and_capability_icons()
    build_milestones()
    upgrade_footers()
    print("[OK] Neural × Spatial v2 asset upgrade complete.")


if __name__ == "__main__":
    main()
