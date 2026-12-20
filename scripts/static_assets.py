"""Generate compact, self-contained technology and contact SVG assets."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET


ICON_FILES = {
    "Python": "python.svg",
    "Java": "java.svg",
    "JavaScript": "javascript.svg",
    "TypeScript": "typescript.svg",
    "C": "c.svg",
    "React": "react.svg",
    "Next.js": "nextdotjs.svg",
    "Tailwind CSS": "tailwindcss.svg",
    "FastAPI": "fastapi.svg",
    "Flask": "flask.svg",
    "Django": "django.svg",
    "Spring Boot": "spring.svg",
    "Node.js": "nodedotjs.svg",
    "Express.js": "express.svg",
    "PostgreSQL": "postgresql.svg",
    "MySQL": "mysql.svg",
    "MongoDB": "mongodb.svg",
    "SQLite": "sqlite.svg",
    "Supabase": "supabase.svg",
    "Firebase": "firebase.svg",
    "Prisma": "prisma.svg",
    "LangGraph": "langgraph.svg",
    "Gemini": "googlegemini.svg",
    "OpenRouter": "openrouter.svg",
    "AWS": "aws.svg",
    "Docker": "docker.svg",
    "Git": "git.svg",
    "GitHub Actions": "githubactions.svg",
    "Vercel": "vercel.svg",
    "Render": "render.svg",
}


def build_stack_svg(theme: str) -> str:
    dark = theme == "dark"
    fg = "#e6edf3" if dark else "#1f2328"
    mono = "#f0f6fc" if dark else "#111827"
    width, height = 760, 250
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="Languages and Tools">',
        '  <style>.title{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}</style>',
        f'  <text x="24" y="34" class="title" font-size="20" font-weight="700" fill="{fg}">Languages and Tools</text>',
    ]

    names = list(ICON_FILES)
    icon_size = 44
    gap = 16
    max_row = 12
    y_positions = [78, 136, 194]
    for row_index, row_start in enumerate(range(0, len(names), max_row)):
        y = y_positions[row_index]
        x = 24
        for name in names[row_start:row_start + max_row]:
            icon_path = Path(__file__).resolve().parent.parent / "assets" / "icons" / ICON_FILES[name]
            if not icon_path.exists():
                continue
            root = ET.parse(icon_path).getroot()
            for elem in root.iter():
                if elem.tag.startswith("{"):
                    elem.tag = elem.tag.rsplit("}", 1)[1]
            for child in list(root):
                if child.tag == "title":
                    root.remove(child)
            viewbox = root.attrib.get("viewBox", "0 0 24 24")
            fill = root.attrib.get("fill")
            if name in {"Next.js", "Flask", "Express.js", "Vercel", "Prisma"}:
                fill = mono
            inner = "".join(
                ET.tostring(child, encoding="unicode", short_empty_elements=True)
                for child in list(root)
            )
            fill_attr = f' fill="{fill}"' if fill else ""
            parts.append(
                f'  <svg x="{x}" y="{y}" width="{icon_size}" height="{icon_size}" '
                f'viewBox="{viewbox}" role="img" aria-label="{name}"{fill_attr}><title>{name}</title>{inner}</svg>'
            )
            x += icon_size + gap

    parts.append("</svg>")
    svg = "\n".join(parts) + "\n"
    ET.fromstring(svg)
    return svg


def build_contact_pill(kind: str, theme: str) -> str:
    dark = theme == "dark"

    if kind == "email":
        width, label = 34, "Email"
        icon = (
            '<rect x="2" y="6" width="30" height="22" rx="4" fill="#ea4335"/>'
            '<path d="M4 9l13 10L30 9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/>'
            '<path d="M4 26l9-9M30 26l-9-9" stroke="#fff" stroke-width="1.8"/>'
        )
    elif kind == "github":
        width, label = 34, "GitHub"
        github = "#f0f6fc" if dark else "#24292f"
        icon = f'<path d="M17 2.5a14.5 14.5 0 0 0-4.6 28.25c.72.13 1-.31 1-.69v-3.02c-4.07.89-4.93-1.73-4.93-1.73-.66-1.69-1.62-2.14-1.62-2.14-1.33-.91.1-.89.1-.89 1.47.1 2.24 1.51 2.24 1.51 1.3 2.23 3.41 1.59 4.24 1.21.13-.95.51-1.59.93-1.96-3.25-.37-6.67-1.63-6.67-7.23 0-1.6.57-2.91 1.51-3.94-.15-.37-.65-1.86.14-3.87 0 0 1.23-.39 4.04 1.51a14 14 0 0 1 7.36 0c2.81-1.9 4.04-1.51 4.04-1.51.79 2.01.29 3.5.14 3.87.94 1.03 1.51 2.34 1.51 3.94 0 5.62-3.43 6.85-6.69 7.21.53.46 1 1.35 1 2.72v4.05c0 .38.27.82 1.01.68A14.5 14.5 0 0 0 17 2.5z" fill="{github}"/>'
    elif kind == "linkedin":
        width, label = 34, "LinkedIn"
        icon = (
            '<rect x="2" y="2" width="30" height="30" rx="5" fill="#0a66c2"/>'
            '<circle cx="9" cy="9" r="2.2" fill="#fff"/>'
            '<rect x="7" y="14" width="4" height="12" rx="1" fill="#fff"/>'
            '<path d="M14 14h4v1.8c1-1.4 2.4-2.2 4.2-2.2 3.2 0 5.8 2.1 5.8 6.6V26h-4.2v-5.2c0-2.1-.8-3.4-2.5-3.4-1.7 0-3.1 1.2-3.1 3.6V26H14z" fill="#fff"/>'
        )
    else:
        raise ValueError(kind)

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 34" width="{width}" height="34" role="img" aria-label="{label}">'
        f'<g>{icon}</g></svg>'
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
