"""Generate compact, self-contained tech stack and contact SVG assets."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET


def _tech_items(theme: str) -> list[dict]:
    is_dark = theme == "dark"
    mono_fg = "#f0f6fc" if is_dark else "#111827"
    mono_muted = "#d1d5db" if is_dark else "#1f2937"
    react_color = "#61dafb" if is_dark else "#087ea4"
    pg_color = "#60a5fa" if is_dark else "#336791"
    mysql_blue = "#60a5fa" if is_dark else "#00758f"
    java_blue = "#79c0ff" if is_dark else "#5382a1"

    return [
        {
            "name": "Python",
            "accent": "#3776AB",
            "icon": (
                '<path d="M11.9 2C7.8 2 8.1 3.8 8.1 3.8v1.9h3.9v.6H6.5S4 6 4 10c0 4 2.2 3.9 2.2 3.9h1.3v-1.9s-.1-2.2 2.2-2.2h3.8s2.1 0 2.1-2V4.1S16 2 11.9 2zm-2 1.2a.7.7 0 1 1 0 1.4.7.7 0 0 1 0-1.4z" fill="#3776AB"/>'
                '<path d="M12.1 22c4.1 0 3.8-1.8 3.8-1.8v-1.9H12v-.6h5.5S20 18 20 14c0-4-2.2-3.9-2.2-3.9h-1.3V12s.1 2.2-2.2 2.2h-3.8s-2.1 0-2.1 2v3.7S8 22 12.1 22zm2-1.2a.7.7 0 1 1 0-1.4.7.7 0 0 1 0 1.4z" fill="#FFD43B"/>'
            ),
        },
        {
            "name": "Java",
            "accent": "#ED8B00",
            "icon": (
                f'<path d="M7 14.5h8.2c0 2.9-1.8 4.7-4.1 4.7-2.4 0-4.1-1.8-4.1-4.7z" fill="none" stroke="{java_blue}" stroke-width="1.6" stroke-linejoin="round"/>'
                f'<path d="M15.3 15.1h1.5a1.5 1.5 0 0 1 0 3h-1.8" fill="none" stroke="{java_blue}" stroke-width="1.5" stroke-linecap="round"/>'
                f'<path d="M5.5 20.8h11.5" stroke="{java_blue}" stroke-width="1.5" stroke-linecap="round"/>'
                '<path d="M9.6 12c-.9-1.3.9-2.3.1-3.8M12.8 11.7c-.8-1.1.8-2.1 0-3.5" fill="none" stroke="#ED8B00" stroke-width="1.5" stroke-linecap="round"/>'
            ),
        },
        {
            "name": "JavaScript",
            "accent": "#F7DF1E",
            "icon": (
                '<rect x="3" y="3" width="18" height="18" rx="3.2" fill="#F7DF1E"/>'
                '<path d="M11.6 11.8v4.6c0 1.5-.8 2.2-2.1 2.2-.9 0-1.6-.4-2-1.1l1.2-.8c.2.4.4.6.8.6.4 0 .7-.2.7-.9v-4.6h1.4zm5.9 4.5c0 1.4-1 2.3-2.6 2.3-1.3 0-2.2-.6-2.7-1.5l1.2-.7c.3.5.7.9 1.4.9.6 0 1-.3 1-.7 0-.5-.4-.7-1.2-1l-.5-.2c-1.2-.5-1.9-1.1-1.9-2.3 0-1.2 1-2.1 2.4-2.1 1.1 0 1.9.4 2.4 1.3l-1.2.7c-.3-.4-.6-.6-1.1-.6-.5 0-.8.3-.8.6 0 .5.3.7 1.1 1l.5.2c1.4.6 2 1.2 2 2.2z" fill="#111827"/>'
            ),
        },
        {
            "name": "TypeScript",
            "accent": "#3178C6",
            "icon": (
                '<rect x="3" y="3" width="18" height="18" rx="3.2" fill="#3178C6"/>'
                '<path d="M11.5 13H9.4v5.5H7.9V13H5.8v-1.3h5.7V13zm6.6 3.4c0 1.3-1 2.2-2.6 2.2-1.2 0-2.1-.5-2.6-1.3l1.1-.8c.4.5.8.8 1.5.8.6 0 1-.3 1-.7s-.4-.7-1.3-1l-.5-.2c-1.1-.4-1.8-1-1.8-2.2 0-1.2 1-2 2.4-2 1.1 0 1.9.4 2.4 1.2l-1.1.7c-.3-.4-.7-.6-1.2-.6-.5 0-.8.2-.8.6s.3.6 1.1.9l.5.2c1.3.5 1.9 1.1 1.9 2.2z" fill="#ffffff"/>'
            ),
        },
        {
            "name": "React",
            "accent": react_color,
            "icon": (
                f'<circle cx="12" cy="12" r="2.1" fill="{react_color}"/>'
                f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{react_color}" stroke-width="1.3"/>'
                f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{react_color}" stroke-width="1.3" transform="rotate(60 12 12)"/>'
                f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{react_color}" stroke-width="1.3" transform="rotate(120 12 12)"/>'
            ),
        },
        {
            "name": "Next.js",
            "accent": mono_fg,
            "icon": (
                f'<circle cx="12" cy="12" r="9" fill="{mono_fg}"/>'
                f'<path d="M8.8 16.2V8.4l7.6 9.4M15.2 8.4v4.9" fill="none" stroke="{"#0d1117" if is_dark else "#ffffff"}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
            ),
        },
        {
            "name": "FastAPI",
            "accent": "#009688",
            "icon": (
                '<circle cx="12" cy="12" r="9" fill="#009688"/>'
                '<path d="M12.7 6.3 7.9 13h3.6l-.8 4.7 5.2-6.7h-3.6l.4-4.7z" fill="#ffffff"/>'
            ),
        },
        {
            "name": "Flask",
            "accent": mono_muted,
            "icon": (
                f'<path d="M9.8 4.2h4.4M10.6 4.2v4.3l-4.2 8.4a1.6 1.6 0 0 0 1.4 2.3h8.4a1.6 1.6 0 0 0 1.4-2.3l-4.2-8.4V4.2" fill="none" stroke="{mono_muted}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                '<path d="M7.7 15.2h8.6l1 2a.8.8 0 0 1-.7 1.2H7.4a.8.8 0 0 1-.7-1.2l1-2z" fill="#39d353" opacity="0.75"/>'
            ),
        },
        {
            "name": "Spring Boot",
            "accent": "#6DB33F",
            "icon": (
                '<path d="M12 3.2 19.6 7.6v8.8L12 20.8 4.4 16.4V7.6L12 3.2z" fill="#6DB33F"/>'
                '<circle cx="12" cy="12.3" r="4.2" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-dasharray="19 8" stroke-dashoffset="-4" stroke-linecap="round"/>'
                '<line x1="12" y1="6.7" x2="12" y2="11.2" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/>'
            ),
        },
        {
            "name": "PostgreSQL",
            "accent": pg_color,
            "icon": (
                f'<path d="M16.5 8.5c0-2.6-2-4.5-4.5-4.5S7.5 5.9 7.5 8.5c0 2.5 1.4 4.8 2.6 5.9v3.8c0 1.1.9 1.8 1.9 1.8.8 0 1.5-.5 1.7-1.3" fill="none" stroke="{pg_color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M16.5 8.5c1.8.2 2.8 1.5 2.5 3.4-.3 1.7-1.4 2.7-2.6 2.9-.7 1.6-.5 4.4-1.7 5.2" fill="none" stroke="{pg_color}" stroke-width="1.6" stroke-linecap="round"/>'
                f'<circle cx="10.4" cy="8.4" r="0.9" fill="{pg_color}"/>'
                f'<circle cx="13.8" cy="8.4" r="0.9" fill="{pg_color}"/>'
            ),
        },
        {
            "name": "MongoDB",
            "accent": "#47A248",
            "icon": (
                '<path d="M12 3.3c1.9 2.9 4.5 5.6 4.5 9.6 0 3-1.8 5.2-4 6.2L12 21l-.5-1.9c-2.2-1-4-3.2-4-6.2 0-4 2.6-6.7 4.5-9.6z" fill="#47A248"/>'
                '<path d="M12 3.3c1.9 2.9 4.5 5.6 4.5 9.6 0 3-1.8 5.2-4 6.2L12 21V3.3z" fill="#58b959"/>'
                '<line x1="12" y1="18.2" x2="12" y2="21.4" stroke="#9ca3af" stroke-width="1.4" stroke-linecap="round"/>'
            ),
        },
        {
            "name": "MySQL",
            "accent": mysql_blue,
            "icon": (
                f'<path d="M4.5 16.5c2.2-4.8 5.5-8.5 9.4-9.5 1.8-.5 3.5.1 4.5 1.2-1.7-.1-3 .6-3.7 1.8 1.5.2 2.9 1 3.7 2.2-1.7-.2-3.2.4-4.2 1.5-.8 1-1.3 2.3-1.6 3.5" fill="none" stroke="{mysql_blue}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
                '<path d="M6.5 18.6h11.2" stroke="#F29111" stroke-width="1.6" stroke-linecap="round"/>'
                '<circle cx="14.6" cy="9.2" r="0.9" fill="#F29111"/>'
            ),
        },
        {
            "name": "Docker",
            "accent": "#2496ED",
            "icon": (
                '<rect x="5.4" y="9.2" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<rect x="8.5" y="9.2" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<rect x="11.6" y="9.2" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<rect x="8.5" y="6.4" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<rect x="11.6" y="6.4" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<rect x="11.6" y="3.6" width="2.5" height="2.2" rx="0.4" fill="#2496ED"/>'
                '<path d="M3.2 12.6h13.8c1-.2 2-.9 2.6-1.9.8.4 1.3 1.2 1.2 2.2-.2 2.9-2.8 5.6-7.6 5.6-5.2 0-9.1-2-10-5.9z" fill="#2496ED"/>'
            ),
        },
        {
            "name": "AWS",
            "accent": "#FF9900",
            "icon": (
                f'<path d="M5.5 12.6c0-1.9 1.5-3.4 3.4-3.4.3 0 .6 0 .9.1A4.2 4.2 0 0 1 17.8 11c1.3.3 2.2 1.4 2.2 2.8 0 1.6-1.3 2.8-2.9 2.8H8.3a2.8 2.8 0 0 1-2.8-4z" fill="none" stroke="{mono_muted}" stroke-width="1.5" stroke-linejoin="round"/>'
                '<path d="M6.2 18.8c3.6 1.8 8.1 1.8 11.8-.3" fill="none" stroke="#FF9900" stroke-width="1.7" stroke-linecap="round"/>'
                '<path d="M16.7 17.4l1.8.8-.8 1.8" fill="none" stroke="#FF9900" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            ),
        },
        {
            "name": "Git",
            "accent": "#F05032",
            "icon": (
                '<rect x="4.8" y="4.8" width="14.4" height="14.4" rx="2.6" transform="rotate(45 12 12)" fill="#F05032"/>'
                '<path d="M9.6 7.5 14.5 12.4M12 9.9v5.4" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round"/>'
                '<circle cx="12" cy="9.9" r="1.4" fill="#ffffff"/>'
                '<circle cx="12" cy="15.4" r="1.4" fill="#ffffff"/>'
                '<circle cx="14.7" cy="12.6" r="1.4" fill="#ffffff"/>'
            ),
        },
    ]


def build_stack_svg(theme: str) -> str:
    is_dark = theme == "dark"
    pill_bg = "#11161d" if is_dark else "#f6f8fa"
    pill_border = "#232b36" if is_dark else "#d0d7de"
    text_color = "#e6edf3" if is_dark else "#1f2328"

    cols = 5
    pill_w = 142
    pill_h = 42
    gap_x = 12
    gap_y = 12
    pad_x = 1
    pad_y = 2
    total_w = 760
    total_h = pad_y * 2 + 3 * pill_h + 2 * gap_y

    items = _tech_items(theme)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}" role="img" aria-label="Technology Stack">',
        "  <style>",
        '    .label { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", system-ui, sans-serif; font-size: 13px; font-weight: 500; }',
        "  </style>",
    ]

    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad_x + c * (pill_w + gap_x)
        y = pad_y + r * (pill_h + gap_y)
        icon_x = x + 13
        icon_y = y + 10
        text_x = x + 42
        text_y = y + 25.5
        parts.append(
            f'  <g>\n'
            f'    <rect x="{x}" y="{y}" width="{pill_w}" height="{pill_h}" rx="9" fill="{pill_bg}" stroke="{pill_border}" stroke-width="1"/>\n'
            f'    <circle cx="{x + pill_w - 11}" cy="{y + 11}" r="2" fill="{item["accent"]}" opacity="0.55"/>\n'
            f'    <g transform="translate({icon_x}, {icon_y}) scale(0.92)">{item["icon"]}</g>\n'
            f'    <text x="{text_x}" y="{text_y}" class="label" fill="{text_color}">{item["name"]}</text>\n'
            f'  </g>'
        )

    parts.append("</svg>")
    svg = "\n".join(parts) + "\n"
    ET.fromstring(svg)
    return svg


def build_contact_pill(kind: str, theme: str) -> str:
    is_dark = theme == "dark"
    bg = "#11161d" if is_dark else "#f6f8fa"
    border = "#232b36" if is_dark else "#d0d7de"
    fg = "#e6edf3" if is_dark else "#1f2328"
    muted = "#8b949e" if is_dark else "#57606a"

    if kind == "email":
        width = 226
        label = "ast.haaa2005@gmail.com"
        accent = "#39d353" if is_dark else "#1a7f37"
        icon = (
            f'<rect x="2.5" y="5" width="15" height="10.5" rx="2" fill="none" stroke="{accent}" stroke-width="1.4"/>'
            f'<path d="M3.2 6l6.8 5 6.8-5" fill="none" stroke="{accent}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif kind == "github":
        width = 178
        label = "github.com/ast-haaa"
        icon = (
            f'<path d="M10 2.5a7.5 7.5 0 0 0-2.37 14.62c.38.07.52-.16.52-.36v-1.28c-2.1.46-2.54-1.01-2.54-1.01-.34-.87-.84-1.1-.84-1.1-.68-.47.05-.46.05-.46.76.05 1.16.78 1.16.78.67 1.15 1.76.82 2.19.63.07-.49.26-.82.48-1.01-1.68-.19-3.44-.84-3.44-3.73 0-.82.3-1.5.78-2.03-.08-.19-.34-.96.07-2 0 0 .64-.2 2.09.78a7.2 7.2 0 0 1 3.8 0c1.45-.98 2.09-.78 2.09-.78.41 1.04.15 1.81.07 2 .49.53.78 1.21.78 2.03 0 2.9-1.77 3.54-3.45 3.72.27.23.51.69.51 1.4v2.07c0 .2.14.44.52.36A7.5 7.5 0 0 0 10 2.5z" fill="{fg}"/>'
        )
    elif kind == "linkedin":
        width = 190
        label = "linkedin.com/in/05ast"
        li_color = "#60a5fa" if is_dark else "#0a66c2"
        icon = (
            f'<rect x="2.5" y="2.5" width="15" height="15" rx="3" fill="{li_color}"/>'
            '<circle cx="6.3" cy="6.6" r="1.05" fill="#ffffff"/>'
            '<rect x="5.4" y="8.8" width="1.8" height="5.8" rx="0.4" fill="#ffffff"/>'
            '<path d="M9.1 8.8h1.7v.85c.4-.6 1.1-.98 1.95-.98 1.55 0 2.45 1.02 2.45 2.75v3.18h-1.8v-2.9c0-.85-.35-1.42-1.12-1.42-.8 0-1.38.58-1.38 1.45v2.87H9.1V8.8z" fill="#ffffff"/>'
        )
    else:
        raise ValueError(f"Unknown contact kind: {kind}")

    height = 34
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{label}">\n'
        f'  <style>.t {{ font-family: "JetBrains Mono", "SFMono-Regular", Consolas, Menlo, monospace; font-size: 11.5px; font-weight: 500; }}</style>\n'
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="8" fill="{bg}" stroke="{border}" stroke-width="1"/>\n'
        f'  <g transform="translate(11, 7)">{icon}</g>\n'
        f'  <text x="38" y="21" class="t" fill="{fg}">{label}</text>\n'
        f'  <circle cx="{width - 11}" cy="17" r="1.6" fill="{muted}" opacity="0.45"/>\n'
        f'</svg>\n'
    )
    ET.fromstring(svg)
    return svg


def main() -> None:
    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (assets_dir / f"stack-{theme}.svg").write_text(build_stack_svg(theme), encoding="utf-8")
        for kind in ("email", "github", "linkedin"):
            (assets_dir / f"contact-{kind}-{theme}.svg").write_text(build_contact_pill(kind, theme), encoding="utf-8")
    print("Generated static stack & contact SVGs.")


if __name__ == "__main__":
    main()
