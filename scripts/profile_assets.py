"""Generate real, cached GitHub dashboard and contribution SVG assets."""

from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path
import sys
from typing import Any

from github_data import GitHubDataError, compute_metrics, fetch_github_snapshot


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA_FILE = ASSETS / "github-data.json"
USERNAME = "ast-haaa"


def esc(value: Any) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_stats_svg(metrics: dict[str, Any], theme: str) -> str:
    dark = theme == "dark"
    bg = "#0d1117" if dark else "#ffffff"
    panel = "#11161d" if dark else "#f6f8fa"
    border = "#242c38" if dark else "#d8dee4"
    fg = "#e6edf3" if dark else "#1f2328"
    muted = "#8b949e" if dark else "#57606a"
    blue = "#79c0ff" if dark else "#0969da"
    green = "#39d353" if dark else "#1a7f37"
    orange = "#f2cc60" if dark else "#9a6700"
    violet = "#b18cff" if dark else "#8250df"
    width, height = 760, 286

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="GitHub development dashboard">',
        "  <style>",
        '    .sans{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}',
        '    .mono{font-family:"JetBrains Mono","SFMono-Regular",Consolas,Menlo,monospace}',
        "  </style>",
        f'  <rect x="1" y="1" width="758" height="284" rx="12" fill="{bg}" stroke="{border}"/>',
        f'  <text x="24" y="34" class="mono" font-size="10" fill="{muted}" letter-spacing="1.2">GITHUB / ACTIVITY</text>',
        f'  <text x="736" y="34" text-anchor="end" class="mono" font-size="10" fill="{green}">LIVE · {esc(metrics["since_label"])}</text>',
    ]

    cards = [
        ("CONTRIBUTIONS", metrics["all_time_total"], green),
        ("CURRENT STREAK", metrics["current_streak"], blue),
        ("LONGEST STREAK", metrics["longest_streak"], violet),
    ]
    if metrics.get("public_repos") is not None:
        cards.append(("PUBLIC REPOS", metrics["public_repos"], orange))
    card_w, gap = 168, 10
    start_x = 24
    for i, (label, value, accent) in enumerate(cards):
        x = start_x + i * (card_w + gap)
        parts += [
            f'  <rect x="{x}" y="50" width="{card_w}" height="72" rx="9" fill="{panel}" stroke="{border}"/>',
            f'  <circle cx="{x+18}" cy="70" r="3" fill="{accent}"/>',
            f'  <text x="{x+16}" y="92" class="mono" font-size="24" font-weight="700" fill="{accent}">{esc(value)}</text>',
            f'  <text x="{x+16}" y="108" class="mono" font-size="8.5" fill="{muted}" letter-spacing=".8">{label}</text>',
        ]

    parts += [
        f'  <rect x="24" y="138" width="454" height="124" rx="9" fill="{panel}" stroke="{border}"/>',
        f'  <text x="40" y="161" class="mono" font-size="9" fill="{muted}" letter-spacing=".9">12-MONTH CONTRIBUTIONS</text>',
    ]
    months = metrics["months"]
    max_count = max([m["count"] for m in months] or [1])
    chart_x, chart_y, chart_w, chart_h = 40, 170, 422, 68
    for i, month in enumerate(months):
        slot = chart_w / len(months)
        bar_w = 18
        x = chart_x + i * slot + (slot - bar_w) / 2
        count = month["count"]
        bar_h = round((count / max_count) * 54) if max_count else 0
        y = chart_y + 54 - bar_h
        parts += [
            f'  <rect x="{x:.1f}" y="{y}" width="{bar_w}" height="{bar_h}" rx="3" fill="{green}" opacity="{0.48 if count == 0 else 0.92}"/>',
            f'  <text x="{x+bar_w/2:.1f}" y="243" text-anchor="middle" class="mono" font-size="8" fill="{muted}">{month["label"]}</text>',
        ]

    parts += [
        f'  <rect x="492" y="138" width="244" height="124" rx="9" fill="{panel}" stroke="{border}"/>',
        f'  <text x="508" y="161" class="mono" font-size="9" fill="{muted}" letter-spacing=".9">LANGUAGE DISTRIBUTION</text>',
    ]
    languages = metrics["languages"][:5]
    if languages:
        y = 178
        for lang in languages:
            pct = lang["pct"]
            parts += [
                f'  <circle cx="512" cy="{y+4}" r="3" fill="{esc(lang["color"])}"/>',
                f'  <text x="521" y="{y+7}" class="sans" font-size="9.5" fill="{fg}">{esc(lang["name"])}</text>',
                f'  <rect x="596" y="{y}" width="112" height="6" rx="3" fill="{border}"/>',
                f'  <rect x="596" y="{y}" width="{112*pct/100:.1f}" height="6" rx="3" fill="{esc(lang["color"])}"/>',
                f'  <text x="722" y="{y+7}" text-anchor="end" class="mono" font-size="8.5" fill="{muted}">{pct:.1f}%</text>',
            ]
            y += 17
    else:
        parts.append(f'  <text x="508" y="190" class="mono" font-size="10" fill="{muted}">Not available</text>')

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_contribution_svg(metrics: dict[str, Any], theme: str) -> str:
    dark = theme == "dark"
    bg = "#0d1117" if dark else "#ffffff"
    panel = "#11161d" if dark else "#f6f8fa"
    border = "#242c38" if dark else "#d8dee4"
    fg = "#e6edf3" if dark else "#1f2328"
    muted = "#8b949e" if dark else "#57606a"
    empty = "#161b22" if dark else "#ebedf0"
    levels = (
        [empty, "#0e4429", "#006d32", "#26a641", "#39d353"]
        if dark else [empty, "#9be9a8", "#40c463", "#30a14e", "#216e39"]
    )
    width, height = 760, 228
    days = {d["date"]: d for d in metrics["rolling_days"]}
    today = date.today()
    start = today - timedelta(days=364)
    # Align Sunday at the beginning of the first week.
    start -= timedelta(days=start.weekday() + 1 if start.weekday() != 6 else 0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="Animated GitHub contribution activity map">',
        "  <style>",
        "    .cell{animation:reveal 5.8s ease-in-out infinite}",
        "    @keyframes reveal{0%,8%{opacity:.18}18%,92%{opacity:1}100%{opacity:.18}}",
        "    .snake{animation:snake 8s linear infinite}",
        "    @keyframes snake{0%{stroke-dashoffset:1200;opacity:0}12%{opacity:.9}78%{stroke-dashoffset:0;opacity:.9}92%,100%{stroke-dashoffset:0;opacity:0}}",
        "    @media(prefers-reduced-motion:reduce){.cell,.snake{animation:none!important}}",
        '    .mono{font-family:"JetBrains Mono","SFMono-Regular",Consolas,Menlo,monospace}',
        "  </style>",
        f'  <rect x="1" y="1" width="758" height="226" rx="12" fill="{bg}" stroke="{border}"/>',
        f'  <text x="24" y="34" class="mono" font-size="10" fill="{muted}" letter-spacing="1.2">CONTRIBUTION / 365 DAYS</text>',
        f'  <text x="736" y="34" text-anchor="end" class="mono" font-size="10" fill="{fg}">{esc(metrics["rolling_total"])} in the last year</text>',
    ]
    grid_x, grid_y, cell, gap = 54, 64, 10, 3
    # Month labels are aligned to each Sunday-started week.
    last_month = None
    snake_points: list[str] = []
    for week in range(53):
        week_date = start + timedelta(days=week * 7)
        month = week_date.strftime("%b")
        if month != last_month:
            parts.append(f'  <text x="{grid_x + week*(cell+gap)}" y="54" class="mono" font-size="8" fill="{muted}">{month}</text>')
            last_month = month
        for weekday in range(7):
            cur = week_date + timedelta(days=weekday)
            if cur > today:
                continue
            iso = cur.isoformat()
            data = days.get(iso)
            level = int(data["level"]) if data else 0
            level = max(0, min(4, level))
            x = grid_x + week * (cell + gap)
            y = grid_y + weekday * (cell + gap)
            delay = (week * 7 + weekday) * 0.012
            parts.append(
                f'  <rect class="cell" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{levels[level]}" style="animation-delay:{delay:.3f}s">'
                f'<title>{iso}: {data["count"] if data else 0} contributions</title></rect>'
            )
            if level > 0:
                snake_points.append(f"{x+cell/2},{y+cell/2}")

    if snake_points:
        parts.append(
            f'  <polyline class="snake" points="{" ".join(snake_points[-90:])}" fill="none" '
            f'stroke="#79c0ff" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" '
            'stroke-dasharray="1200" stroke-dashoffset="1200" opacity="0"/>'
        )

    parts += [
        f'  <text x="54" y="205" class="mono" font-size="8.5" fill="{muted}">LESS</text>',
    ]
    lx = 92
    for i, color in enumerate(levels):
        parts.append(f'  <rect x="{lx+i*14}" y="197" width="10" height="10" rx="2" fill="{color}"/>')
    parts.append(f'  <text x="{lx+62}" y="205" class="mono" font-size="8.5" fill="{muted}">MORE</text>')
    parts.append(f'  <text x="736" y="205" text-anchor="end" class="mono" font-size="8.5" fill="{muted}">ast-haaa</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def load_cached_metrics() -> dict[str, Any] | None:
    if not DATA_FILE.exists():
        return None
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (json.JSONDecodeError, OSError):
        return None


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    try:
        snapshot = fetch_github_snapshot(USERNAME)
        metrics = compute_metrics(snapshot)
        DATA_FILE.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
        print("Fetched live public GitHub data.")
    except GitHubDataError as exc:
        print(f"Live fetch failed: {exc}", file=sys.stderr)
        metrics = load_cached_metrics()
        if metrics is None:
            print("No cached data is available; generated assets unchanged.", file=sys.stderr)
            return 1
        print("Using last successfully generated cache.", file=sys.stderr)

    for theme in ("dark", "light"):
        (ASSETS / f"stats-{theme}.svg").write_text(build_stats_svg(metrics, theme), encoding="utf-8")
        (ASSETS / f"contributions-{theme}.svg").write_text(build_contribution_svg(metrics, theme), encoding="utf-8")
    print("Generated dashboard and contribution assets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
