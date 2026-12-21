"""
fetch_github_stats.py — Fetches genuine GitHub data for kausikhussain.

Supports:
  - Authenticated GraphQL (when GITHUB_TOKEN env var is set, e.g. in GitHub Actions)
    for accurate contributionsCollection, PR/issue counts, and commit-by-language.
  - Unauthenticated fallback using GitHub public REST API + public contributions
    calendar HTML (never fabricates missing fields; marks unavailable metrics None).

Safe failure policy:
  - If fetching fails completely, preserves the previous cache JSON if present and
    exits with status 0 + warning so callers never overwrite valid SVG outputs.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional

import requests

USERNAME = os.environ.get("GITHUB_USERNAME", "kausikhussain")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
DATA_DIR = os.environ.get("ANALYTICS_DATA_DIR", os.path.join("assets", "neural-spatial", "analytics"))
CACHE_PATH = os.path.join(DATA_DIR, "github_stats.json")
TZ_IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

TIMEOUT = 15


def gh_headers(graphql: bool = False) -> Dict[str, str]:
    h = {
        "User-Agent": f"{USERNAME}-profile-analytics",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    if graphql:
        h["Content-Type"] = "application/json"
    return h


def fetch_graphql_summary() -> Optional[Dict[str, Any]]:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        createdAt
        followers { totalCount }
        following { totalCount }
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
          totalCount
          nodes {
            name
            isFork
            stargazerCount
            forkCount
            primaryLanguage { name }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        pullRequests(states: [OPEN, CLOSED, MERGED]) { totalCount }
        issues(states: [OPEN, CLOSED]) { totalCount }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
          commitContributionsByRepository(maxRepositories: 50) {
            repository {
              name
              primaryLanguage { name }
            }
            contributions { totalCount }
          }
        }
      }
    }
    """
    resp = requests.post(
        "https://api.github.com/graphql",
        headers=gh_headers(graphql=True),
        json={"query": query, "variables": {"login": USERNAME}},
        timeout=TIMEOUT,
    )
    if resp.status_code != 200:
        print(f"[WARN] GraphQL HTTP {resp.status_code}: {resp.text[:200]}", file=sys.stderr)
        return None
    payload = resp.json()
    if "errors" in payload and not payload.get("data", {}).get("user"):
        print(f"[WARN] GraphQL errors: {payload['errors']}", file=sys.stderr)
        return None
    return payload.get("data", {}).get("user")


def fetch_public_contributions_html() -> Dict[str, Any]:
    """Parse https://github.com/users/<user>/contributions for 365-day counts."""
    url = f"https://github.com/users/{USERNAME}/contributions"
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=TIMEOUT)
    resp.raise_for_status()
    html = resp.text

    # Map td id -> (date, level)
    cell_meta: Dict[str, Dict[str, Any]] = {}
    for m in re.finditer(
        r'<td[^>]*id="(contribution-day-component-[^"]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"',
        html,
    ):
        cell_meta[m.group(1)] = {"date": m.group(2), "level": int(m.group(3)), "count": 0}
    # Handle reversed attribute order too
    if not cell_meta:
        for m in re.finditer(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"[^>]*data-level="(\d)"',
            html,
        ):
            cell_meta[m.group(2)] = {"date": m.group(1), "level": int(m.group(3)), "count": 0}

    # Parse tooltip counts linked via for="<id>"
    for tm in re.finditer(
        r'<tool-tip[^>]*for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>',
        html,
    ):
        cid, text = tm.group(1), tm.group(2).strip()
        if cid in cell_meta:
            if text.lower().startswith("no contribution"):
                cell_meta[cid]["count"] = 0
            else:
                cm = re.search(r"(\d+)\s+contribution", text)
                if cm:
                    cell_meta[cid]["count"] = int(cm.group(1))

    # Fallback if tooltips didn't match: extract date + level directly
    days = sorted(cell_meta.values(), key=lambda d: d["date"])
    if not days:
        found = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
        seen = {}
        for d, lv in found:
            seen[d] = {"date": d, "level": int(lv), "count": None}
        days = sorted(seen.values(), key=lambda d: d["date"])

    # Headline total
    total_headline = None
    tm = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html, re.I)
    if tm:
        total_headline = int(tm.group(1).replace(",", ""))

    sum_counts = sum(d["count"] for d in days if isinstance(d["count"], int))
    total = total_headline if total_headline is not None else (sum_counts if days else None)
    return {"days": days, "total": total, "source": "github_public_contributions_html"}


def compute_streaks(days: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not days:
        return {"current_streak": None, "current_start": None, "current_end": None,
                "longest_streak": None, "longest_start": None, "longest_end": None,
                "active_days": None, "total_days": 0}

    def is_active(d: Dict[str, Any]) -> bool:
        if isinstance(d.get("count"), int):
            return d["count"] > 0
        return d.get("level", 0) > 0

    longest = 0
    l_start = l_end = None
    run = 0
    r_start = None
    active_days = 0
    for d in days:
        if is_active(d):
            active_days += 1
            if run == 0:
                r_start = d["date"]
            run += 1
            if run > longest:
                longest = run
                l_start, l_end = r_start, d["date"]
        else:
            run = 0
            r_start = None

    # Current streak: allow today to be 0 if yesterday was active (matches GitHub convention)
    idx = len(days) - 1
    if idx >= 0 and not is_active(days[idx]):
        idx -= 1
    curr = 0
    c_end = days[idx]["date"] if idx >= 0 and is_active(days[idx]) else None
    c_start = c_end
    while idx >= 0 and is_active(days[idx]):
        curr += 1
        c_start = days[idx]["date"]
        idx -= 1

    return {
        "current_streak": curr,
        "current_start": c_start,
        "current_end": c_end,
        "longest_streak": longest,
        "longest_start": l_start,
        "longest_end": l_end,
        "active_days": active_days,
        "total_days": len(days),
    }


def fetch_rest_profile_and_repos() -> Dict[str, Any]:
    user = requests.get(f"https://api.github.com/users/{USERNAME}", headers=gh_headers(), timeout=TIMEOUT)
    user.raise_for_status()
    u = user.json()

    repos: List[Dict[str, Any]] = []
    page = 1
    while page <= 5:
        r = requests.get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}&sort=updated",
            headers=gh_headers(),
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        batch = r.json()
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return {"user": u, "repos": repos}


def fetch_commit_hours() -> Dict[str, Any]:
    """Derive hourly push activity in IST (UTC+5:30) from recent public GitHub events."""
    hours = [0] * 24
    events_sampled = 0
    commits_sampled = 0
    earliest = None
    latest = None
    for page in range(1, 4):
        try:
            r = requests.get(
                f"https://api.github.com/users/{USERNAME}/events/public?per_page=100&page={page}",
                headers=gh_headers(),
                timeout=TIMEOUT,
            )
            if r.status_code != 200:
                break
            evs = r.json()
            if not isinstance(evs, list) or not evs:
                break
            for ev in evs:
                if ev.get("type") != "PushEvent":
                    continue
                ts = ev.get("created_at")
                if not ts:
                    continue
                t_ist = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(TZ_IST)
                n_commits = ev.get("payload", {}).get("size")
                if not isinstance(n_commits, int) or n_commits <= 0:
                    n_commits = max(1, len(ev.get("payload", {}).get("commits", [])))
                hours[t_ist.hour] += n_commits
                events_sampled += 1
                commits_sampled += n_commits
                d_str = t_ist.strftime("%Y-%m-%d")
                if earliest is None or d_str < earliest:
                    earliest = d_str
                if latest is None or d_str > latest:
                    latest = d_str
        except Exception as exc:
            print(f"[WARN] events page {page} failed: {exc}", file=sys.stderr)
            break
    return {
        "hours_ist": hours,
        "events_sampled": events_sampled,
        "commits_sampled": commits_sampled,
        "window_start": earliest,
        "window_end": latest,
        "timezone": "IST (UTC+5:30)",
    }


def fetch_weekly_buckets(days: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not days:
        return []
    weeks: Dict[str, int] = defaultdict(int)
    for d in days:
        dt_obj = dt.date.fromisoformat(d["date"])
        # Monday of week
        monday = dt_obj - dt.timedelta(days=dt_obj.weekday())
        key = monday.isoformat()
        cnt = d["count"] if isinstance(d.get("count"), int) else (d.get("level", 0) or 0)
        weeks[key] += cnt
    items = [{"week_start": k, "count": v} for k, v in sorted(weeks.items())]
    return items[-52:]


def main() -> int:
    os.makedirs(DATA_DIR, exist_ok=True)
    generated_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    try:
        gql = fetch_graphql_summary()
        rest = fetch_rest_profile_and_repos()
        u = rest["user"]
        repos = rest["repos"]
        orig_repos = [r for r in repos if not r.get("fork")]
        fork_repos = [r for r in repos if r.get("fork")]

        total_stars = sum(r.get("stargazers_count", 0) for r in repos)
        total_forks_received = sum(r.get("forks_count", 0) for r in orig_repos)

        # Primary languages by original repo count
        lang_repo_counts = Counter((r.get("language") or "Other") for r in orig_repos)
        lang_repo_list = [{"name": k, "count": v} for k, v in lang_repo_counts.most_common()]

        # GraphQL or public HTML contributions
        days: List[Dict[str, Any]] = []
        total_contribs_year: Optional[int] = None
        contrib_source = "github_public_contributions_html"
        prs_total: Optional[int] = None
        issues_total: Optional[int] = None
        commit_lang_list: List[Dict[str, Any]] = []
        commits_year_public: Optional[int] = None
        repos_contributed_year: Optional[int] = None
        bytes_lang_list: List[Dict[str, Any]] = []

        if gql:
            cc = gql.get("contributionsCollection", {})
            cal = cc.get("contributionCalendar", {})
            level_map = {
                "NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
                "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4,
            }
            for w in cal.get("weeks", []):
                for d in w.get("contributionDays", []):
                    days.append({
                        "date": d["date"],
                        "count": d["contributionCount"],
                        "level": level_map.get(d.get("contributionLevel", "NONE"), 0),
                    })
            days.sort(key=lambda x: x["date"])
            total_contribs_year = cal.get("totalContributions")
            contrib_source = "github_graphql_api"
            prs_total = gql.get("pullRequests", {}).get("totalCount")
            issues_total = gql.get("issues", {}).get("totalCount")
            commits_year_public = cc.get("totalCommitContributions")
            repos_contributed_year = cc.get("totalRepositoryContributions")

            # Commit contributions by repo primary language (last 365d)
            cl_counter: Counter = Counter()
            for entry in cc.get("commitContributionsByRepository", []):
                lg = (entry.get("repository", {}).get("primaryLanguage") or {}).get("name") or "Other"
                cl_counter[lg] += entry.get("contributions", {}).get("totalCount", 0)
            commit_lang_list = [{"name": k, "count": v} for k, v in cl_counter.most_common() if v > 0]

            # Repo language byte share (all original public repos)
            bl_counter: Counter = Counter()
            for rn in gql.get("repositories", {}).get("nodes", []):
                if rn.get("isFork"):
                    continue
                for edge in (rn.get("languages") or {}).get("edges", []):
                    lg = edge["node"]["name"]
                    bl_counter[lg] += edge["size"]
            bytes_lang_list = [{"name": k, "bytes": v} for k, v in bl_counter.most_common()]
        else:
            pub = fetch_public_contributions_html()
            days = pub["days"]
            total_contribs_year = pub["total"]
            contrib_source = pub["source"]
            # Public search API fallback for PRs & issues (only 2 lightweight calls)
            for key, q in [
                ("prs", f"author:{USERNAME}+type:pr"),
                ("issues", f"author:{USERNAME}+type:issue"),
            ]:
                try:
                    sr = requests.get(
                        f"https://api.github.com/search/issues?q={q}&per_page=1",
                        headers=gh_headers(), timeout=TIMEOUT,
                    )
                    if sr.status_code == 200:
                        val = sr.json().get("total_count")
                        if key == "prs":
                            prs_total = val
                        else:
                            issues_total = val
                except Exception:
                    pass

        streaks = compute_streaks(days)
        weekly = fetch_weekly_buckets(days)
        hourly = fetch_commit_hours()

        out: Dict[str, Any] = {
            "username": USERNAME,
            "generated_at": generated_at,
            "source_mode": "graphql+rest" if gql else "public_rest+contributions_html",
            "profile": {
                "public_repos": u.get("public_repos", len(repos)),
                "original_repos": len(orig_repos),
                "fork_repos": len(fork_repos),
                "followers": u.get("followers", 0),
                "following": u.get("following", 0),
                "total_stars_public": total_stars,
                "forks_received_original": total_forks_received,
                "account_created": (u.get("created_at") or "")[:10],
                "prs_public_total": prs_total,
                "issues_public_total": issues_total,
                "commits_last_year": commits_year_public,
                "repos_contributed_last_year": repos_contributed_year,
            },
            "contributions": {
                "source": contrib_source,
                "window_start": days[0]["date"] if days else None,
                "window_end": days[-1]["date"] if days else None,
                "total_last_year": total_contribs_year,
                "streaks": streaks,
                "days": days,
                "weekly": weekly,
            },
            "languages": {
                "by_original_repo_count": lang_repo_list,
                "by_commit_last_year": commit_lang_list,
                "by_byte_size_original": bytes_lang_list,
            },
            "hourly": hourly,
        }

        with open(CACHE_PATH, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, indent=2)
        print(f"[OK] Saved {CACHE_PATH} | mode={out['source_mode']} | repos={out['profile']['public_repos']} | contribs={total_contribs_year} | days={len(days)}")
        return 0
    except Exception as exc:
        print(f"[WARN] Live fetch failed ({exc}); preserving previous cache if present.", file=sys.stderr)
        return 0 if os.path.exists(CACHE_PATH) else 1


if __name__ == "__main__":
    raise SystemExit(main())
