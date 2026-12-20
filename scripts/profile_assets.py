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
    border = "#242c38" if dark else "#d8dee4"
    fg = "#e6edf3" if dark else "#1f2328"
    muted = "#8b949e" if dark else "#57606a"
    green = "#39d353" if dark else "#1a7f37"
    width = 760
    languages = metrics.get("languages") or []
    height = 178 if languages else 118

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="GitHub development activity">',
        "  <style>",
        '    .sans{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}',
        '    .mono{font-family:"JetBrains Mono","SFMono-Regular",Consolas,Menlo,monospace}',
        "  </style>",
        f'  <rect x="1" y="1" width="758" height="{height-2}" rx="12" fill="{bg}" stroke="{border}"/>',
        f'  <text x="24" y="34" class="mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">DEVELOPMENT / ACTIVITY</text>',
        f'  <text x="736" y="34" text-anchor="end" class="mono" font-size="8.5" fill="{muted}">UPDATED {esc(metrics["as_of"])}</text>',
    ]

    metric_values = [
        ("365 DAYS", metrics["rolling_total"]),
        ("CURRENT STREAK", metrics["current_streak"]),
        ("LONGEST STREAK", metrics["longest_streak"]),
    ]
    if metrics.get("public_repos") is not None:
        metric_values.append(("PUBLIC REPOS", metrics["public_repos"]))

    metric_w = 712 / len(metric_values)
    for i, (label, value) in enumerate(metric_values):
        x = 24 + i * metric_w
        if i > 0:
            parts.append(
                f'  <line x1="{x:.1f}" y1="55" x2="{x:.1f}" y2="96" stroke="{border}" stroke-width="1"/>'
            )
        parts += [
            f'  <text x="{x:.1f}" y="79" class="sans" font-size="29" font-weight="700" fill="{green if i == 0 else fg}">{esc(value)}</text>',
            f'  <text x="{x:.1f}" y="99" class="mono" font-size="8.5" fill="{muted}" letter-spacing=".7">{label}</text>',
        ]

    if languages:
        parts.append(f'  <line x1="24" y1="112" x2="736" y2="112" stroke="{border}" stroke-width="1"/>')
        parts.append(f'  <text x="24" y="131" class="mono" font-size="8" fill="{muted}" letter-spacing=".8">LANGUAGES</text>')
        bar_x, bar_y, bar_w, bar_h = 106, 124, 630, 7
        cursor = bar_x
        segments = languages[:5]
        for lang in segments:
            seg_w = bar_w * lang["pct"] / 100
            parts.append(
                f'  <rect x="{cursor:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" '
                f'rx="3.5" fill="{esc(lang["color"])}"/>'
            )
            cursor += seg_w
        legend_y = 158
        legend_x = 106
        for i, lang in enumerate(segments):
            if i > 0:
                legend_x += 112
            if legend_x > 700:
                break
            parts += [
                f'  <circle cx="{legend_x}" cy="{legend_y-3}" r="2.5" fill="{esc(lang["color"])}"/>',
                f'  <text x="{legend_x+7}" y="{legend_y}" class="sans" font-size="8.5" fill="{fg}">{esc(lang["name"])}</text>',
                f'  <text x="{legend_x+7}" y="{legend_y+11}" class="mono" font-size="7.5" fill="{muted}">{lang["pct"]:.1f}%</text>',
            ]

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_contribution_svg(metrics: dict[str, Any], theme: str) -> str:
    dark = theme == "dark"
    bg = "#0d1117" if dark else "#ffffff"
    border = "#242c38" if dark else "#d8dee4"
    fg = "#e6edf3" if dark else "#1f2328"
    muted = "#8b949e" if dark else "#57606a"
    empty = "#161b22" if dark else "#ebedf0"
    levels = (
        [empty, "#0e4429", "#006d32", "#26a641", "#39d353"]
        if dark else [empty, "#9be9a8", "#40c463", "#30a14e", "#216e39"]
    )
    width, height = 760, 208
    days = {d["date"]: d for d in metrics["rolling_days"]}
    today = date.fromisoformat(metrics["as_of"]) if metrics.get("as_of") else date.today()
    start = today - timedelta(days=364)
    sunday_offset = (start.weekday() + 1) % 7
    start -= timedelta(days=sunday_offset)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="Animated GitHub contribution activity map">',
        "  <style>",
        "    .active{animation:traverse 8s ease-in-out infinite}",
        "    @keyframes traverse{0%,74%,100%{opacity:.72}82%{opacity:1;stroke-width:1.6}}",
        "    @media(prefers-reduced-motion:reduce){.active{animation:none!important}}",
        '    .mono{font-family:"JetBrains Mono","SFMono-Regular",Consolas,Menlo,monospace}',
        "  </style>",
        f'  <rect x="1" y="1" width="758" height="{height-2}" rx="12" fill="{bg}" stroke="{border}"/>',
        f'  <text x="24" y="34" class="mono" font-size="10" fill="{muted}" letter-spacing="1.2">CONTRIBUTION / 365 DAYS</text>',
        f'  <text x="736" y="34" text-anchor="end" class="mono" font-size="10" fill="{fg}">{esc(metrics["rolling_total"])} in the last year</text>',
    ]
    grid_x, grid_y, cell, gap = 54, 64, 9, 4
    labeled_months: set[str] = set()
    active_index = 0
    total_active = sum(1 for d in metrics["rolling_days"] if d["count"] > 0)
    for week in range(53):
        week_date = start + timedelta(days=week * 7)
        month_for_label = None
        for weekday in range(7):
            cur = week_date + timedelta(days=weekday)
            if cur > today:
                continue
            month_key = f"{cur.year}-{cur.month}"
            if cur.day <= 7 and month_key not in labeled_months:
                month_for_label = cur.strftime("%b")
                labeled_months.add(month_key)
            iso = cur.isoformat()
            data = days.get(iso)
            level = int(data["level"]) if data else 0
            level = max(0, min(4, level))
            x = grid_x + week * (cell + gap)
            y = grid_y + weekday * (cell + gap)
            class_name = " active" if level > 0 else ""
            stroke = ""
            style = ""
            if level > 0:
                delay = 8 * active_index / max(total_active, 1)
                style = f' style="animation-delay:-{delay:.3f}s"'
                stroke = ' stroke="#79c0ff" stroke-width=".5"'
                active_index += 1
            parts.append(
                f'  <rect class="cell{class_name}" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" '
                f'fill="{levels[level]}"{stroke}{style}>'
                f'<title>{iso}: {data["count"] if data else 0} contributions</title></rect>'
            )
        if month_for_label:
            parts.append(
                f'  <text x="{grid_x + week*(cell+gap)}" y="54" class="mono" font-size="8" fill="{muted}">{month_for_label}</text>'
            )

    parts += [
        f'  <text x="54" y="190" class="mono" font-size="8" fill="{muted}">LESS</text>',
    ]
    lx = 88
    for i, color in enumerate(levels):
        parts.append(f'  <rect x="{lx+i*13}" y="182" width="9" height="9" rx="2" fill="{color}"/>')
    parts.append(f'  <text x="{lx+64}" y="190" class="mono" font-size="8" fill="{muted}">MORE</text>')
    parts.append(f'  <text x="736" y="190" text-anchor="end" class="mono" font-size="8" fill="{muted}">ast-haaa</text>')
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
