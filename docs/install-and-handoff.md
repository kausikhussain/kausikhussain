# Neural Viewport — Installation, Profile Recommendations & Verification Handoff

## 1. Local Branch & Package
- **Branch:** `feat/neural-viewport` (branched cleanly from `main` at `3560607`; remote `main`, `output`, and `output-analytics` were **NOT** modified).
- **Delivery package:** `kausikhussain-neural-viewport.zip` and `neural-viewport.patch` created in `C:\Users\kausi\.gemini\antigravity\scratch\`.

## 2. Applying & Publishing When Ready
```bash
git checkout main
git merge --no-ff feat/neural-viewport
git push origin main
```
After pushing, trigger **Neural Viewport Stats** once from GitHub **Actions** (or wait for its 12-hour schedule) to create `output-nv`. To switch the README to live auto-updating URLs after `output-nv` exists, replace `./assets/neural-viewport/activity/` in `README.md` with `https://raw.githubusercontent.com/kausikhussain/kausikhussain/output-nv/`.

## 3. Recommended Profile Bio & 6 Suggested Repository Pins
- **Recommended GitHub Bio (`≤160 chars`):**  
  `3D Web Development × AI/ML · B.Tech CSE, SIT Sambalpur '27 · SIH '25 Finalist (JanSehat) · Three.js, React Three Fiber, Python & PyTorch`
- **Website Field:** `https://kausikhussain-portfolio.vercel.app/`
- **6 Suggested Pinned Repositories:**
  1. `VERTERA` — flagship architectural 3D world (`vertera.vercel.app`)
  2. `DI-UGMT` — original semi-supervised ML indoor localization research
  3. `Ecliptara-Observatory` — zero-bundler Three.js orbital observatory (`ecliptara.vercel.app`)
  4. `devdocs-ai` — grounded FastAPI + ChromaDB RAG assistant
  5. `RaceCraft` — KTM Bikeville 3D showroom with Playwright E2E (`racecraft-six.vercel.app`)
  6. `VERON` — React Three Fiber + Gemini AI fashion atelier (`veron-drab.vercel.app`)

## 4. Verification Status Summary
- **Trained model:** `python experiments/learned-knot/train.py` & `verify.py` (seed `42`, `2→32→32→3`, `1,251` params, final unseen halfway-angle RMSE **`0.002800`**, max error `0.00822`).
- **Bot-gated links (not confirmed broken):** `https://www.linkedin.com/in/skkausik/` returned HTTP `999` (LinkedIn anti-bot); `https://leetcode.com/u/Kausik_05/` returned HTTP `403` (Cloudflare challenge; verified active via `leetcard.jacoblin.cool/Kausik_05`).
- **Honest scope disclosures:** `JanSehat` is credited as a team fork (`kunalsanga/Jansehat`) and not medically validated; `TechNova-S3` explicitly documents rule-based trend extrapolation with a placeholder CV layer; `VERTERA` runs in sandbox concept-demo mode.
- **Not performed automatically:** Pushing `feat/neural-viewport` to `main`, executing `neural-viewport-stats.yml` on hosted GitHub Actions, or rendering on live `github.com/kausikhussain` (left untouched per instructions until approved).
