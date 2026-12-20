"""Generate compact, self-contained technology and contact SVG assets."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET


CATEGORIES = [
    ("LANGUAGES", ["Python", "Java", "JavaScript", "TypeScript", "C"]),
    ("FRONTEND", ["React", "Next.js", "Tailwind CSS"]),
    ("BACKEND", ["FastAPI", "Flask", "Django", "Spring Boot", "Node.js", "Express.js"]),
    ("DATA", ["PostgreSQL", "MySQL", "MongoDB", "SQLite", "Supabase", "Firebase", "Prisma"]),
    ("INTELLIGENCE", ["LangGraph", "OpenAI", "Gemini", "OpenRouter", "Agentic AI", "LLM Integration", "RAG"]),
    ("PLATFORM", ["AWS", "Docker", "Git", "GitHub Actions", "Vercel", "Render"]),
]


def _color_map(theme: str) -> dict[str, str]:
    dark = theme == "dark"
    mono = "#f0f6fc" if dark else "#111827"
    return {
        "Python": "#3776AB", "Java": "#ED8B00", "JavaScript": "#F7DF1E", "TypeScript": "#3178C6",
        "C": "#A8B9CC", "React": "#61DAFB" if dark else "#087EA4", "Next.js": mono,
        "Tailwind CSS": "#38BDF8", "FastAPI": "#009688", "Flask": mono, "Django": "#44B78B",
        "Spring Boot": "#6DB33F", "Node.js": "#5FA04E", "Express.js": mono,
        "PostgreSQL": "#336791", "MySQL": "#00758F", "MongoDB": "#47A248", "SQLite": "#74A6C9",
        "Supabase": "#3FCF8E", "Firebase": "#FFCA28", "Prisma": "#2D3748",
        "LangGraph": "#A78BFA", "OpenAI": "#10A37F", "Gemini": "#4285F4", "OpenRouter": "#6D5DFB",
        "Agentic AI": "#39D353", "LLM Integration": "#79C0FF", "RAG": "#79C0FF",
        "AWS": "#FF9900", "Docker": "#2496ED", "Git": "#F05032", "GitHub Actions": "#2088FF",
        "Vercel": mono, "Render": "#46E3B7",
    }


def _icon(name: str, color: str) -> str:
    if name == "React":
        return (
            f'<circle cx="12" cy="12" r="2" fill="{color}"/>'
            f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{color}" stroke-width="1.2"/>'
            f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{color}" stroke-width="1.2" transform="rotate(60 12 12)"/>'
            f'<ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="{color}" stroke-width="1.2" transform="rotate(120 12 12)"/>'
        )
    if name in {"JavaScript", "TypeScript"}:
        letters = "JS" if name == "JavaScript" else "TS"
        text_color = "#111827" if name == "JavaScript" else "#ffffff"
        return (
            f'<rect x="3" y="3" width="18" height="18" rx="3" fill="{color}"/>'
            f'<text x="12" y="16.5" text-anchor="middle" font-family="Arial,sans-serif" '
            f'font-size="8.5" font-weight="800" fill="{text_color}">{letters}</text>'
        )
    if name == "Python":
        return (
            '<path d="M12 3c-4 0-3.8 1.7-3.8 1.7v2h3.8v.7H6.2S3 7.7 3 12s2.8 4.1 2.8 4.1h1.7v-2S7.4 12 9.8 12h3.9s2.5 0 2.5-2.4V5.4S16.5 3 12 3zm-2 1.2a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6z" fill="#3776AB"/>'
            '<path d="M12 21c4 0 3.8-1.7 3.8-1.7v-2H12v-.7h5.8S21 16.3 21 12s-2.8-4.1-2.8-4.1h-1.7v2s.1 2.1-2.3 2.1H10.3S7.8 12 7.8 14.4v4.2S7.5 21 12 21zm2-1.2a.8.8 0 1 1 0-1.6.8.8 0 0 1 0 1.6z" fill="#FFD43B"/>'
        )
    if name == "Docker":
        return (
            f'<rect x="3.5" y="10" width="3" height="3" rx=".5" fill="{color}"/>'
            f'<rect x="7" y="10" width="3" height="3" rx=".5" fill="{color}"/>'
            f'<rect x="10.5" y="10" width="3" height="3" rx=".5" fill="{color}"/>'
            f'<rect x="7" y="6.5" width="3" height="3" rx=".5" fill="{color}"/>'
            f'<rect x="10.5" y="6.5" width="3" height="3" rx=".5" fill="{color}"/>'
            f'<path d="M3 13.5h14c1.2 0 2.1-.7 2.7-1.7.8 1 1.2 2.2.9 3.4-.5 2.4-2.8 4.1-6.7 4.1C8.3 19.3 4 17.2 3 13.5z" fill="{color}"/>'
        )
    if name == "Git":
        return (
            f'<rect x="5" y="5" width="14" height="14" rx="2" transform="rotate(45 12 12)" fill="{color}"/>'
            '<path d="M8.5 7.5 15 14m-3-3v5" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>'
            '<circle cx="12" cy="11" r="1.2" fill="#fff"/><circle cx="12" cy="16" r="1.2" fill="#fff"/>'
        )
    if name == "Java":
        return (
            f'<path d="M7 14h9c0 3-2 5-4.5 5S7 17 7 14z" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M9.5 12c-1-1.3 1-2.2.2-3.8M13 12c-1-1.2 1-2.1.2-3.5" fill="none" stroke="#f89820" stroke-width="1.4" stroke-linecap="round"/>'
        )
    letters = "".join(part[0] for part in name.split())[:2].upper()
    return (
        f'<rect x="2" y="2" width="20" height="20" rx="5" fill="{color}" opacity="0.12"/>'
        f'<circle cx="12" cy="12" r="7.2" fill="none" stroke="{color}" stroke-width="1.25"/>'
        f'<text x="12" y="15" text-anchor="middle" font-family="Arial,sans-serif" '
        f'font-size="6.4" font-weight="700" fill="{color}">{letters}</text>'
    )


def build_stack_svg(theme: str) -> str:
    dark = theme == "dark"
    bg = "#0d1117" if dark else "#ffffff"
    panel = "#11161d" if dark else "#f6f8fa"
    border = "#242c38" if dark else "#d8dee4"
    fg = "#e6edf3" if dark else "#1f2328"
    muted = "#8b949e" if dark else "#57606a"
    colors = _color_map(theme)
    width, height = 760, 332
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="Technology stack and expertise">',
        "  <style>",
        '    .mono { font-family: "JetBrains Mono","SFMono-Regular",Consolas,Menlo,monospace; }',
        '    .sans { font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif; }',
        "    .tool { transition: opacity .2s ease; }",
        "    .tool-dot { animation: breathe 3.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }",
        "    @keyframes breathe { 0%,100% { opacity:.55 } 50% { opacity:1 } }",
        "    @media (prefers-reduced-motion: reduce) { .tool-dot { animation:none } }",
        "  </style>",
        f'  <rect x="1" y="1" width="758" height="{height-2}" rx="12" fill="{bg}" stroke="{border}"/>',
    ]

    parts += [
        f'  <text x="24" y="38" class="sans" font-size="19" font-weight="700" fill="{fg}">Languages and Tools</text>',
        f'  <text x="736" y="38" text-anchor="end" class="mono" font-size="9" fill="{muted}" letter-spacing="1">ENGINEERING TOOLKIT</text>',
        f'  <line x1="24" y1="52" x2="736" y2="52" stroke="{border}"/>',
    ]

    y = 68
    row_h = 42
    for category, names in CATEGORIES:
        label_x = 24
        label_width = 84
        label_y = y + 18
        is_ai = category == "INTELLIGENCE"
        label_color = "#a78bfa" if is_ai else muted
        parts.append(
            f'  <text x="{label_x}" y="{label_y}" class="mono" font-size="8.5" font-weight="700" '
            f'fill="{label_color}" letter-spacing=".8">{category}</text>'
        )

        content_x = label_x + label_width
        gap = 7
        available = width - content_x - 24
        cols = len(names)
        chip_w = (available - gap * (cols - 1)) / cols
        if chip_w < 74:
            cols = 5
            chip_w = (available - gap * (cols - 1)) / cols

        for j, name in enumerate(names):
            row = j // cols
            col = j % cols
            x = content_x + col * (chip_w + gap)
            chip_y = y - 1 + row * 34
            accent = colors[name]
            fill = "#161b22" if is_ai and dark else ("#f1f5f9" if is_ai else panel)
            stroke = "#7c3aed" if is_ai and dark else ("#c4b5fd" if is_ai else border)
            compact = chip_w < 102
            font_size = "8.5" if compact else "9.5"
            if len(name) > 12:
                font_size = "7.2"
            elif len(name) > 9:
                font_size = "7.8"
            icon_x = x + 7
            text_x = x + 34
            text_width = chip_w - 40
            parts.append(
                f'  <g class="tool">'
                f'<rect x="{x:.1f}" y="{chip_y}" width="{chip_w:.1f}" height="30" rx="7" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>'
                f'<g transform="translate({icon_x:.1f},{chip_y+3:.1f}) scale(.77)">{_icon(name, accent)}</g>'
                f'<text x="{text_x:.1f}" y="{chip_y+19:.1f}" class="sans" font-size="{font_size}" font-weight="600" fill="{fg}">{name}</text>'
                f'<circle class="tool-dot" cx="{x+chip_w-6:.1f}" cy="{chip_y+6:.1f}" r="1.5" fill="{accent}" opacity=".7"/>'
                f'</g>'
            )
        y += row_h

    parts.append("</svg>")
    svg = "\n".join(parts) + "\n"
    ET.fromstring(svg)
    return svg


def build_contact_pill(kind: str, theme: str) -> str:
    dark = theme == "dark"
    bg = "#11161d" if dark else "#f6f8fa"
    border = "#232b36" if dark else "#d0d7de"
    fg = "#e6edf3" if dark else "#1f2328"
    accent = "#39d353" if dark else "#1a7f37"

    if kind == "email":
        width, label = 226, "ast.haaa2005@gmail.com"
        icon = (f'<rect x="2.5" y="5" width="15" height="10.5" rx="2" fill="none" stroke="{accent}" stroke-width="1.4"/>'
                f'<path d="M3.2 6l6.8 5 6.8-5" fill="none" stroke="{accent}" stroke-width="1.4"/>')
    elif kind == "github":
        width, label = 178, "github.com/ast-haaa"
        icon = f'<path d="M10 2.5a7.5 7.5 0 0 0-2.37 14.62c.38.07.52-.16.52-.36v-1.28c-2.1.46-2.54-1.01-2.54-1.01-.34-.87-.84-1.1-.84-1.1-.68-.47.05-.46.05-.46.76.05 1.16.78 1.16.78.67 1.15 1.76.82 2.19.63.07-.49.26-.82.48-1.01-1.68-.19-3.44-.84-3.44-3.73 0-.82.3-1.5.78-2.03-.08-.19-.34-.96.07-2 0 0 .64-.2 2.09.78a7.2 7.2 0 0 1 3.8 0c1.45-.98 2.09-.78 2.09-.78.41 1.04.15 1.81.07 2 .49.53.78 1.21.78 2.03 0 2.9-1.77 3.54-3.45 3.72.27.23.51.69.51 1.4v2.07c0 .2.14.44.52.36A7.5 7.5 0 0 0 10 2.5z" fill="{fg}"/>'
    elif kind == "linkedin":
        width, label = 190, "linkedin.com/in/05ast"
        li = "#60a5fa" if dark else "#0a66c2"
        icon = (f'<rect x="2.5" y="2.5" width="15" height="15" rx="3" fill="{li}"/>'
                '<circle cx="6.3" cy="6.6" r="1.05" fill="#fff"/>'
                '<rect x="5.4" y="8.8" width="1.8" height="5.8" rx=".4" fill="#fff"/>'
                '<path d="M9.1 8.8h1.7v.85c.4-.6 1.1-.98 1.95-.98 1.55 0 2.45 1.02 2.45 2.75v3.18h-1.8v-2.9c0-.85-.35-1.42-1.12-1.42-.8 0-1.38.58-1.38 1.45v2.87H9.1z" fill="#fff"/>')
    else:
        raise ValueError(kind)

    height = 34
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{label}">'
        f'<style>.t{{font-family:"JetBrains Mono","SFMono-Regular",Consolas,monospace;font-size:11.5px;font-weight:500}}</style>'
        f'<rect x=".75" y=".75" width="{width-1.5}" height="{height-1.5}" rx="8" fill="{bg}" stroke="{border}"/>'
        f'<g transform="translate(11,7)">{icon}</g><text x="38" y="21" class="t" fill="{fg}">{label}</text>'
        f'</svg>'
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
