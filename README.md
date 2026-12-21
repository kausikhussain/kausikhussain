<div align="center">

  <!-- 01 · PORTFOLIO ENTRY & ANIMATED HERO -->
  <p>
    <a href="https://kausikhussain-portfolio.vercel.app/"><strong>Explore Interactive Portfolio &#8599;</strong></a>
    &nbsp;·&nbsp; <code>kausikhussain-portfolio.vercel.app</code>
  </p>

  <a href="https://kausikhussain-portfolio.vercel.app/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/hero-desktop-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/hero-desktop-light.svg" />
      <img src="./assets/neural-viewport/hero-desktop-dark.svg" alt="Kausik Hussain — Neural Viewport: 3D Web Development × AI/ML (@kausikhussain). Features a learned trefoil knot predicted by a 2→32→32→3 neural network." width="100%" />
    </picture>
  </a>

  <sub>
    Variants: <a href="./assets/neural-viewport/hero-desktop-still-dark.svg">reduced-motion still</a> ·
    <a href="./assets/neural-viewport/hero-mobile-dark.svg">compact mobile composition</a> ·
    <a href="./experiments/learned-knot/viewer.html">local interactive viewer source</a>
  </sub>

  <br /><br />

  <!-- 02 · FIVE NAVIGATION CONTROLS & VERIFIED STATUS ROW -->
  <a href="#about"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/nav-about-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/nav-about-light.svg" /><img src="./assets/neural-viewport/nav-about-dark.svg" alt="About" width="146" /></picture></a>&nbsp;<a href="#projects"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/nav-projects-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/nav-projects-light.svg" /><img src="./assets/neural-viewport/nav-projects-dark.svg" alt="Projects" width="146" /></picture></a>&nbsp;<a href="#stack"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/nav-stack-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/nav-stack-light.svg" /><img src="./assets/neural-viewport/nav-stack-dark.svg" alt="Stack" width="146" /></picture></a>&nbsp;<a href="#activity"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/nav-activity-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/nav-activity-light.svg" /><img src="./assets/neural-viewport/nav-activity-dark.svg" alt="Activity" width="146" /></picture></a>&nbsp;<a href="#contact"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/nav-contact-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/nav-contact-light.svg" /><img src="./assets/neural-viewport/nav-contact-dark.svg" alt="Contact" width="146" /></picture></a>

  <br /><br />

  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/status-row-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/status-row-light.svg" />
    <img src="./assets/neural-viewport/status-row-dark.svg" alt="Domains: 3D Web × AI/ML | Academics: B.Tech CSE, SIT Sambalpur '27 | Recognition: SIH 2025 Finalist (JanSehat team)" width="100%" />
  </picture>

</div>

---

<a id="about"></a>

## 03 · Dual Identity — One Shared Object

One object moves through both disciplines: a **3D curve** observed as sample points, predicted by a `2 → 32 → 32 → 3` neural network, meshed into a wireframe, and shaded into the finished trefoil on the cover.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/dual-identity-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/dual-identity-light.svg" />
  <img src="./assets/neural-viewport/dual-identity-dark.svg" alt="Dual identity diagram: 3D Web Developer (geometry → materials → shaders → camera → interaction) and AI/ML Engineer (observations → features → training → evaluation → inference) meeting at Learned Knot." width="100%" />
</picture>

<table>
<tr>
<td width="50%" valign="top">

<b>3D Web Developer — <code>geometry.ts</code></b>

```ts
export function buildTubeRings(
  cl: Vec3[], r = 0.34, s = 10
) {
  const n = cl.length;
  return cl.map((p, i) => {
    const t = norm(sub(
      cl[(i + 1) % n], cl[(i - 1 + n) % n]
    ));
    const up: Vec3 =
      Math.abs(t[2]) < 0.9 ? [0,0,1] : [0,1,0];
    const normal = norm(cross(t, up));
    const binorm = cross(t, normal);
    return Array.from({ length: s }, (_, k) => {
      const a = (2 * Math.PI * k) / s;
      const ca = Math.cos(a) * r;
      const sa = Math.sin(a) * r;
      return [
        p[0] + normal[0]*ca + binorm[0]*sa,
        p[1] + normal[1]*ca + binorm[1]*sa,
        p[2] + normal[2]*ca + binorm[2]*sa,
      ];
    });
  });
}
```

<sub>Full source: <a href="./experiments/learned-knot/geometry.ts"><code>experiments/learned-knot/geometry.ts</code></a></sub>

</td>
<td width="50%" valign="top">

<b>AI / ML Engineer — <code>inference.py</code></b>

```python
def _tanh(x, W, b):
    return [
        math.tanh(b[j] + sum(
            x[i] * W[i][j] for i in range(len(x))
        ))
        for j in range(len(b))
    ]

def predict_knot(t, w=MODEL["final_weights"]):
    h1 = _tanh([math.cos(t), math.sin(t)],
               w["W1"], w["b1"])
    h2 = _tanh(h1, w["W2"], w["b2"])
    W3, b3 = w["W3"], w["b3"]
    return tuple(
        b3[j] + sum(
            h2[i] * W3[i][j]
            for i in range(len(h2))
        )
        for j in range(3)
    )
```

<sub>Full source: <a href="./experiments/learned-knot/inference.py"><code>experiments/learned-knot/inference.py</code></a></sub>

</td>
</tr>
</table>

---

## 04 · Personal Profile

> **“I build 3D interfaces that help people explore spaces and machine learning models that help devices find their place in them.”**

I am **Kausik Hussain** (`@kausikhussain`), a Computer Science undergraduate (**B.Tech CSE, Silicon Institute of Technology, Sambalpur · 2023–2027**) focused on **3D web development** and **applied AI/ML**. With my team, I reached the **Smart India Hackathon 2025** national finals with **JanSehat**, a multilingual AI-assisted telemedicine platform.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/profile-card-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/profile-card-light.svg" />
  <img src="./assets/neural-viewport/profile-card-dark.svg" alt="Personal profile: B.Tech CSE at SIT Sambalpur (2023–2027), 3D Web Development and Applied AI/ML, Three.js / R3F / TypeScript / Python / PyTorch / FastAPI, SIH 2025 Finalist (JanSehat team)." width="100%" />
</picture>

---

<a id="projects"></a>

## 05 · Selected Projects (10 Verified Builds)

Generated from [data/projects.json](./data/projects.json) (verified `2026-12-22`). Row 1 pairs a flagship **3D build** beside an **AI/ML research project**. Every graphic opens the verified live demo when deployed, or the repository otherwise.

<!-- ROW 1: VERTERA + DI-UGMT -->
<table width="100%">
<tr>
<td width="50%" valign="top" align="center">
  <a href="https://vertera.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-01-vertera-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-01-vertera-light.svg" /><img src="./assets/neural-viewport/card-01-vertera-dark.svg" width="100%" alt="VERTERA — Interactive 3D architectural hotel with exploded floors and suite selection." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/VERTERA">VERTERA source</a> (concept demo)</sub>
</td>
<td width="50%" valign="top" align="center">
  <a href="https://github.com/kausikhussain/DI-UGMT"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-02-diugmt-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-02-diugmt-light.svg" /><img src="./assets/neural-viewport/card-02-diugmt-dark.svg" width="100%" alt="DI-UGMT — Semi-supervised Wi-Fi indoor localization research manuscript." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/DI-UGMT">DI-UGMT paper &amp; repo</a></sub>
</td>
</tr>
<!-- ROW 2: ECLIPTARA + DEVDOCS AI -->
<tr>
<td width="50%" valign="top" align="center">
  <a href="https://ecliptara.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-03-ecliptara-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-03-ecliptara-light.svg" /><img src="./assets/neural-viewport/card-03-ecliptara-dark.svg" width="100%" alt="Ecliptara — Zero-bundler Three.js orbital observatory with NASA NeoWs and CelesTrak SGP4 tracking." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/Ecliptara-Observatory">Ecliptara source</a> (8/8 tests)</sub>
</td>
<td width="50%" valign="top" align="center">
  <a href="https://github.com/kausikhussain/devdocs-ai"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-04-devdocs-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-04-devdocs-light.svg" /><img src="./assets/neural-viewport/card-04-devdocs-dark.svg" width="100%" alt="DevDocs AI — Grounded RAG documentation assistant with page-level ChromaDB citations." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/devdocs-ai">DevDocs AI source</a> (Docker Compose)</sub>
</td>
</tr>
<!-- ROW 3: JANSEHAT + VERON -->
<tr>
<td width="50%" valign="top" align="center">
  <a href="https://jansehat.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-05-jansehat-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-05-jansehat-light.svg" /><img src="./assets/neural-viewport/card-05-jansehat-dark.svg" width="100%" alt="JanSehat — SIH 2025 National Finalist multilingual telemedicine platform (team fork)." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/Jansehat">JanSehat source</a> (team fork · <code>kunalsanga/Jansehat</code> · not medically validated)</sub>
</td>
<td width="50%" valign="top" align="center">
  <a href="https://veron-drab.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-06-veron-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-06-veron-light.svg" /><img src="./assets/neural-viewport/card-06-veron-dark.svg" width="100%" alt="VERON — Interactive 3D fashion atelier with React Three Fiber, GSAP, and Gemini AI styling." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/VERON">VERON source</a></sub>
</td>
</tr>
<!-- ROW 4: DRIFTX + TECHNOVA-S3 -->
<tr>
<td width="50%" valign="top" align="center">
  <a href="https://driftx-phi.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-07-driftx-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-07-driftx-light.svg" /><img src="./assets/neural-viewport/card-07-driftx-dark.svg" width="100%" alt="DriftX — Editorial streetwear frontend using GSAP Flip and Lenis smooth scroll." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/DriftX">DriftX source</a></sub>
</td>
<td width="50%" valign="top" align="center">
  <a href="https://github.com/kausikhussain/TechNova-S3"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-08-technova-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-08-technova-light.svg" /><img src="./assets/neural-viewport/card-08-technova-dark.svg" width="100%" alt="TechNova-S3 — CrowdShield Kotlin prototype with rule-based trend-extrapolation scoring." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/TechNova-S3">TechNova-S3 source</a> (prototype · placeholder CV layer)</sub>
</td>
</tr>
<!-- ROW 5: RACECRAFT + PORTFOLIO -->
<tr>
<td width="50%" valign="top" align="center">
  <a href="https://racecraft-six.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-09-racecraft-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-09-racecraft-light.svg" /><img src="./assets/neural-viewport/card-09-racecraft-dark.svg" width="100%" alt="RaceCraft — KTM Bikeville 3D motorcycle showroom built with Next.js 16, Three.js, GSAP, and Playwright." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/RaceCraft">RaceCraft source</a> (Playwright E2E)</sub>
</td>
<td width="50%" valign="top" align="center">
  <a href="https://kausikhussain-portfolio.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/card-10-portfolio-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/card-10-portfolio-light.svg" /><img src="./assets/neural-viewport/card-10-portfolio-dark.svg" width="100%" alt="Personal Portfolio — Interactive Next.js 16 and React Three Fiber portfolio." /></picture></a><br />
  <sub><a href="https://github.com/kausikhussain/kausikhussain-portfolio">Portfolio source</a></sub>
</td>
</tr>
</table>

---

<a id="stack"></a>

## 06 · Current Work & Technical Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/experiment-queue-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/experiment-queue-light.svg" />
  <img src="./assets/neural-viewport/experiment-queue-dark.svg" alt="Recent work and experiment log covering VERTERA, RaceCraft, DevDocs AI, DI-UGMT, and Learned Knot." width="100%" />
</picture>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/stack-overview-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/stack-overview-light.svg" />
  <img src="./assets/neural-viewport/stack-overview-dark.svg" alt="Technical stack grouped into 3D & Motion, Machine Learning, and secondary Product Engineering." width="100%" />
</picture>

- **3D & Motion:** `Three.js`, `React Three Fiber`, `WebGL`, `GLSL` *(exploring)*, `GSAP`, `ScrollTrigger`, `Lenis`, `Blender` *(asset workflow)*
- **Machine Learning:** `Python`, `NumPy`, `PyTorch`, `scikit-learn`, `embeddings & retrieval (RAG / ChromaDB)` — *verified across DI-UGMT, DevDocs AI, Victus, and Learned Knot*
- **Product Engineering (supporting):** `TypeScript`, `React`, `Next.js`, `FastAPI`, `Node.js`, `PostgreSQL / MongoDB / SQLite`, `Vercel / Docker Compose`

---

## 07 · Engineering Practice & Learned Knot

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/engineering-practice-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/engineering-practice-light.svg" />
  <img src="./assets/neural-viewport/engineering-practice-dark.svg" alt="Graphics trade-off (deferred WebGL + merged geometry) and ML evaluation choice (unseen halfway-angle RMSE cross-checked in pure Python)." width="100%" />
</picture>

<br />

<details open>
  <summary><strong>Learned Knot — Reproducible Trefoil Network (2 → 32 → 32 → 3 · seed 42 · Val RMSE 0.00280)</strong></summary>

  <br />

  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/learned-knot-strip-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/learned-knot-strip-light.svg" />
    <img src="./assets/neural-viewport/learned-knot-strip-dark.svg" alt="Four real training checkpoints at epochs 0, 80, 320, and 2400 showing unseen halfway-angle RMSE dropping from 1.41716 to 0.00280." width="100%" />
  </picture>

  <ul>
    <li><strong>What the model learned:</strong> Continuous centerline mapping <code>(cos t, sin t) → (sin t + 2 sin 2t, cos t − 2 cos 2t, −1.12 sin 3t)</code> from 128 uniform training samples (<code>1,251</code> parameters, <code>tanh</code> hidden layers).</li>
    <li><strong>What the renderer created:</strong> Parallel-transported cross-section rings, perspective projection, depth sorting, directional shading, and the cyan → violet → coral palette.</li>
    <li><strong>Verified sources:</strong> <a href="./experiments/learned-knot/train.py">train.py</a> · <a href="./experiments/learned-knot/verify.py">verify.py</a> · <a href="./experiments/learned-knot/weights.json">weights.json</a> · <a href="./experiments/learned-knot/results.json">results.json</a> · <a href="./experiments/learned-knot/viewer.html">viewer.html</a> <em>(interactive drag/keyboard/checkpoint viewer runs locally; GitHub README renders pre-computed artwork only)</em>.</li>
  </ul>

  <pre><code>python experiments/learned-knot/train.py    # Deterministic retrain (seed 42)
python experiments/learned-knot/verify.py   # Pure-Python RMSE cross-check (128 unseen midpoints)
python -m http.server 4173                  # Open /experiments/learned-knot/viewer.html</code></pre>

</details>

---

<a id="activity"></a>

## 08 · Automated GitHub Activity

Real public and GraphQL-scoped telemetry for `@kausikhussain`, refreshed via [.github/workflows/neural-viewport-stats.yml](./.github/workflows/neural-viewport-stats.yml) (12-hour schedule + manual dispatch → dedicated `output-nv` branch, preserving the last valid output on failure).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/activity/landscape-3d-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/activity/landscape-3d-light.svg" />
  <img src="./assets/neural-viewport/activity/landscape-3d-dark.svg" alt="3D isometric contribution landscape from Dec 21, 2025 to Dec 21, 2026 (1,391 contributions)." width="100%" />
</picture>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/activity/trace-animated-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/activity/trace-animated-light.svg" />
  <img src="./assets/neural-viewport/activity/trace-animated-dark.svg" alt="Animated coral trace traveling across real active contribution days over the past year." width="100%" />
</picture>

<details>
  <summary><strong>Expand Detailed Analytics (6 Panels · Streaks · 52-Week Chart)</strong></summary>

  <br />

  <img src="./assets/neural-viewport/activity/streak-summary.svg" width="100%" alt="Streak summary: 1,391 contributions in last 365 days, 31-day current streak, 31-day longest streak." />

  <table width="100%">
    <tr>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-01-contributions.svg" width="100%" alt="Contributions and active days (GraphQL 365-day window)." /></td>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-02-code-bytes.svg" width="100%" alt="Code share by language in bytes across original public repositories." /></td>
    </tr>
    <tr>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-03-repo-langs.svg" width="100%" alt="Original public repositories by primary language (forks excluded)." /></td>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-04-commit-langs.svg" width="100%" alt="Recent commit distribution by language over the last 365 days (GraphQL)." /></td>
    </tr>
    <tr>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-05-public-activity.svg" width="100%" alt="Public engineering activity: repos, stars, PRs, issues, followers." /></td>
      <td width="50%" valign="top"><img src="./assets/neural-viewport/activity/panel-06-commit-hours.svg" width="100%" alt="Commit hours in Asia/Kolkata (IST, UTC+5:30) from recent public push events." /></td>
    </tr>
  </table>

  <img src="./assets/neural-viewport/activity/weekly-52.svg" width="100%" alt="Last 52 complete weeks contribution chart." />

  <sub>Scopes: Contributions, streaks, and commit-by-language use the 365-day GraphQL window. Repo language counts and byte shares exclude forks. Commit hours reflect the sampled recent public PushEvent window in <code>Asia/Kolkata</code>.</sub>

</details>

---

<a id="contact"></a>

## 09 · Contact & Closing

Interested in collaborating on **3D interfaces**, **scientific visualization**, or **applied ML**? Reach out directly:

<p align="center">
  <a href="https://kausikhussain-portfolio.vercel.app/"><strong>Portfolio</strong></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/skkausik/"><strong>LinkedIn</strong></a> &nbsp;·&nbsp;
  <a href="mailto:kausik1027@gmail.com"><strong>kausik1027@gmail.com</strong></a> &nbsp;·&nbsp;
  <a href="https://leetcode.com/u/Kausik_05/"><strong>LeetCode</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/kausikhussain?tab=repositories"><strong>Repositories</strong></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/neural-viewport/footer-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/neural-viewport/footer-light.svg" />
  <img src="./assets/neural-viewport/footer-dark.svg" alt="Converging trefoil strands around the KH monogram. Kausik Hussain — Neural Viewport." width="100%" />
</picture>
