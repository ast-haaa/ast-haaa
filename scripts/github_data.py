"""Fetch and compute real public GitHub statistics and contribution data."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import json
import os
import re
import time
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "ast-haaa-profile-generator/1.0"
RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}

LANGUAGE_COLORS: dict[str, str] = {
    "TypeScript": "#3178c6",
    "Python": "#3572a5",
    "Java": "#e3a857",
    "JavaScript": "#f1e05a",
    "CSS": "#663399",
    "HTML": "#e34c26",
    "Kotlin": "#a97bff",
    "Go": "#00add8",
    "Rust": "#dea584",
    "C++": "#f34b7d",
    "C": "#555555",
    "Shell": "#89e051",
    "Dockerfile": "#384d54",
    "Makefile": "#427819",
}


class GitHubDataError(RuntimeError):
    """Raised when public GitHub data cannot be fetched or parsed reliably."""


def _http_get(url: str, token: str | None = None, is_api: bool = False, timeout: int = 20) -> str:
    headers = {"User-Agent": USER_AGENT}
    if is_api:
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"

    last_err: Exception | None = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in RETRYABLE_HTTP_CODES and attempt < 2:
                time.sleep(1.5 * (2**attempt))
                continue
            raise GitHubDataError(f"HTTP {exc.code} fetching {url}: {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(1.5 * (2**attempt))
                continue
            raise GitHubDataError(f"Network error fetching {url}: {exc}") from exc

    raise GitHubDataError(f"Failed fetching {url}: {last_err}")


def _get_json(url: str, token: str | None = None) -> Any:
    raw = _http_get(url, token=token, is_api=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GitHubDataError(f"Invalid JSON from {url}: {exc}") from exc


def parse_contribution_html(html: str) -> dict[str, dict[str, int]]:
    """Parse GitHub's public contribution calendar HTML into {YYYY-MM-DD: {count, level}}."""
    # Match data-date, id, and data-level regardless of attribute ordering inside <td>
    td_tags = re.findall(r"<td\b[^>]*data-date=\"\d{4}-\d{2}-\d{2}\"[^>]*>", html)
    if not td_tags:
        raise GitHubDataError("Contribution calendar cells not found in HTML response")

    tooltips = dict(re.findall(r'<tool-tip\b[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html))
    days: dict[str, dict[str, int]] = {}
    for tag in td_tags:
        date_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        id_m = re.search(r'id="([^"]+)"', tag)
        lvl_m = re.search(r'data-level="(\d+)"', tag)
        if not (date_m and lvl_m):
            continue
        day_str = date_m.group(1)
        level = int(lvl_m.group(1))
        count = 0
        if id_m and id_m.group(1) in tooltips:
            tip = tooltips[id_m.group(1)].strip()
            count_m = re.match(r"(\d[\d,]*)\s+contributions?", tip, re.IGNORECASE)
            if count_m:
                count = int(count_m.group(1).replace(",", ""))
        elif level > 0:
            # Fallback if tooltip text format ever changes while level > 0
            count = level
        days[day_str] = {"count": count, "level": level}

    if len(days) < 300:
        raise GitHubDataError(f"Expected >=300 calendar cells, parsed only {len(days)}")
    return days


def fetch_github_snapshot(username: str, token: str | None = None) -> dict[str, Any]:
    """Fetch user metadata, owned non-fork repository languages, and contribution calendars."""
    token = token or os.environ.get("GITHUB_TOKEN") or None

    user: dict[str, Any] = {}
    repos: list[dict[str, Any]] = []
    try:
        user = _get_json(f"https://api.github.com/users/{username}", token=token)
        if not isinstance(user, dict) or "login" not in user:
            raise GitHubDataError(f"Unexpected user payload for {username}")

        for page in range(1, 11):
            batch = _get_json(
                f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=pushed&page={page}",
                token=token,
            )
            if not isinstance(batch, list):
                raise GitHubDataError("Unexpected repos payload")
            repos.extend(batch)
            if len(batch) < 100:
                break
    except GitHubDataError:
        # Public HTML remains available when the REST API is rate-limited.
        # Keep a conservative metadata fallback; languages are omitted when
        # they cannot be verified.
        public_repos: int | None = None
        created_at = ""
        try:
            profile_html = _http_get(f"https://github.com/{username}", is_api=False)
            repo_match = re.search(
                r'<meta name="description" content="[^"]* has (\d+) repositories available',
                profile_html,
                re.IGNORECASE,
            )
            if repo_match:
                public_repos = int(repo_match.group(1))
            joined_match = re.search(
                r"Joined on ([A-Z][a-z]+ \d{1,2}, \d{4})",
                profile_html,
            )
            if joined_match:
                created_at = datetime.strptime(joined_match.group(1), "%b %d, %Y").date().isoformat()
        except GitHubDataError:
            pass
        user = {"login": username, "public_repos": public_repos, "created_at": created_at}

    lang_totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        if repo.get("size", 0) <= 0:
            continue
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = _get_json(lang_url, token=token)
            if isinstance(langs, dict):
                for lang, byte_count in langs.items():
                    if isinstance(byte_count, int) and byte_count > 0:
                        lang_totals[lang] = lang_totals.get(lang, 0) + byte_count
        except GitHubDataError:
            # Public API rate limits vary by runner. Preserve repository and
            # contribution data and omit languages rather than failing the whole snapshot.
            break

    rolling_html = _http_get(f"https://github.com/users/{username}/contributions", is_api=False)
    rolling_days = parse_contribution_html(rolling_html)

    created_at = user.get("created_at", "")
    created_year = int(created_at[:4]) if len(created_at) >= 4 and created_at[:4].isdigit() else date.today().year
    end_year = int(max(rolling_days.keys())[:4])

    all_days: dict[str, dict[str, int]] = {}
    for year in range(created_year, end_year + 1):
        year_html = _http_get(
            f"https://github.com/users/{username}/contributions?from={year}-01-01&to={year}-12-31",
            is_api=False,
        )
        all_days.update(parse_contribution_html(year_html))

    return {
        "user": user,
        "repos": repos,
        "lang_totals": lang_totals,
        "rolling_days": rolling_days,
        "all_days": all_days,
    }


def _fmt_span(start_iso: str | None, end_iso: str | None) -> str:
    if not start_iso or not end_iso:
        return "No active streak"
    s = date.fromisoformat(start_iso)
    e = date.fromisoformat(end_iso)
    if s == e:
        return s.strftime("%b %d, %Y")
    if s.year == e.year:
        return f"{s.strftime('%b %d')} – {e.strftime('%b %d')}"
    return f"{s.strftime('%b %d, %y')} – {e.strftime('%b %d, %y')}"


def compute_metrics(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Compute streaks, repository summary, language percentages, and monthly series."""
    user = snapshot["user"]
    repos = snapshot["repos"]
    lang_totals: dict[str, int] = snapshot["lang_totals"]
    rolling_days: dict[str, dict[str, int]] = snapshot["rolling_days"]
    all_days: dict[str, dict[str, int]] = snapshot["all_days"]

    sorted_rolling_dates = sorted(rolling_days.keys())
    today_iso = sorted_rolling_dates[-1]
    today_d = date.fromisoformat(today_iso)

    rolling_list = [
        {"date": d, "count": rolling_days[d]["count"], "level": rolling_days[d]["level"]}
        for d in sorted_rolling_dates
    ]
    rolling_total = sum(item["count"] for item in rolling_list)
    active_days_rolling = sum(1 for item in rolling_list if item["count"] > 0)
    daily_avg_rolling = rolling_total / len(rolling_list) if rolling_list else 0.0

    best_day_count = 0
    best_day_date = today_iso
    for item in rolling_list:
        if item["count"] >= best_day_count:
            best_day_count = item["count"]
            best_day_date = item["date"]

    # All-time total & longest streak across continuous calendar dates up to today_iso
    sorted_all_dates = sorted(d for d in all_days if d <= today_iso)
    all_time_total = sum(all_days[d]["count"] for d in sorted_all_dates)

    longest_streak = 0
    longest_start: str | None = None
    longest_end: str | None = None
    run_len = 0
    run_start: str | None = None
    prev_d: date | None = None

    for d_str in sorted_all_dates:
        cur_d = date.fromisoformat(d_str)
        cnt = all_days[d_str]["count"]
        if cnt > 0 and (prev_d is None or (cur_d - prev_d).days == 1) and run_len > 0:
            run_len += 1
        elif cnt > 0:
            run_len = 1
            run_start = d_str
        else:
            run_len = 0
            run_start = None
        if run_len >= longest_streak and run_len > 0:
            longest_streak = run_len
            longest_start = run_start
            longest_end = d_str
        prev_d = cur_d

    # Current streak: ends today if > 0 today, else checks yesterday
    anchor = today_d
    if all_days.get(anchor.isoformat(), {}).get("count", 0) == 0:
        anchor = today_d - timedelta(days=1)

    current_streak = 0
    cur_start: str | None = None
    cur_end: str | None = None
    probe = anchor
    while all_days.get(probe.isoformat(), {}).get("count", 0) > 0:
        if cur_end is None:
            cur_end = probe.isoformat()
        cur_start = probe.isoformat()
        current_streak += 1
        probe -= timedelta(days=1)

    # 12-month series ending at today_d's month
    months: list[dict[str, Any]] = []
    y, m = today_d.year, today_d.month
    month_keys: list[tuple[int, int]] = []
    for _ in range(12):
        month_keys.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    month_keys.reverse()

    for my, mm in month_keys:
        prefix = f"{my:04d}-{mm:02d}-"
        total = sum(v["count"] for k, v in all_days.items() if k.startswith(prefix) and k <= today_iso)
        months.append(
            {
                "key": f"{my:04d}-{mm:02d}",
                "label": date(my, mm, 1).strftime("%b"),
                "count": total,
            }
        )

    # Language breakdown (top 5 + Other if any remainder)
    total_bytes = sum(lang_totals.values())
    ordered_langs = sorted(lang_totals.items(), key=lambda kv: (-kv[1], kv[0]))
    languages: list[dict[str, Any]] = []
    if total_bytes > 0:
        top = ordered_langs[:5]
        other_bytes = sum(v for _, v in ordered_langs[5:])
        for name, b in top:
            languages.append(
                {
                    "name": name,
                    "bytes": b,
                    "pct": round((b / total_bytes) * 100.0, 1),
                    "color": LANGUAGE_COLORS.get(name, "#8b949e"),
                }
            )
        if other_bytes > 0:
            languages.append(
                {
                    "name": "Other",
                    "bytes": other_bytes,
                    "pct": round((other_bytes / total_bytes) * 100.0, 1),
                    "color": "#6e7681",
                }
            )

    owned_repos = [r for r in repos if not r.get("fork")]
    cutoff_dt = (today_d - timedelta(days=365)).isoformat()
    active_repos_year = sum(1 for r in owned_repos if (r.get("pushed_at") or "")[:10] >= cutoff_dt)

    created_dt = user.get("created_at", "")
    since_label = datetime.fromisoformat(created_dt.replace("Z", "+00:00")).strftime("%b %Y") if created_dt else ""

    return {
        "username": user.get("login", "ast-haaa"),
        "as_of": today_iso,
        "public_repos": int(user.get("public_repos")) if isinstance(user.get("public_repos"), int) else None,
        "owned_repos": len(owned_repos),
        "active_repos_year": active_repos_year,
        "since_label": since_label,
        "total_languages": len(ordered_langs),
        "all_time_total": all_time_total,
        "rolling_total": rolling_total,
        "active_days_rolling": active_days_rolling,
        "daily_avg_rolling": daily_avg_rolling,
        "best_day_count": best_day_count,
        "best_day_label": date.fromisoformat(best_day_date).strftime("%b %d") if best_day_count > 0 else "—",
        "current_streak": current_streak,
        "current_streak_span": _fmt_span(cur_start, cur_end),
        "longest_streak": longest_streak,
        "longest_streak_span": _fmt_span(longest_start, longest_end),
        "months": months,
        "languages": languages,
        "rolling_days": rolling_list,
    }
