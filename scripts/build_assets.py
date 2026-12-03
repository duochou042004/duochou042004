#!/usr/bin/env python3
"""Build the animated SVG illustrations used by README.md into assets/.

Every asset shares one look: a dark "terminal" panel, .NET-purple and
Spring-green glows, and CSS animations. Three rules keep them robust:

* The first frame is always complete. Anything that moves starts visible (or
  uses negative animation delays), so renderers that show an SVG as a still
  image, such as GitHub Mobile and link previews, never show a blank card.
* prefers-reduced-motion turns every animation off.
* No external fonts or images: icons are inlined, text uses system fonts.

Icons come from skillicons.dev (MIT), Simple Icons (CC0) and Primer
Octicons (MIT), fetched at build time from pinned versions.

Usage:  python3 scripts/build_assets.py
"""

from __future__ import annotations

import math
import random
import re
import urllib.request
from functools import lru_cache
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

SKILLICONS = "https://skillicons.dev/icons?i={}"
SIMPLE_ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@16.36.0/icons/{}.svg"
OCTICONS = "https://cdn.jsdelivr.net/npm/@primer/octicons@19.42.0/build/svg/{}.svg"

C = {
    "bg0": "#0d1117", "bg1": "#161b22", "card": "#161b22", "raised": "#21262d",
    "border": "#30363d", "text": "#e6edf3", "soft": "#c9d1d9", "muted": "#8b949e",
    "dim": "#6e7681", "purple": "#a371f7", "violet": "#8957e5", "dotnet": "#512BD4",
    "green": "#3fb950", "spring": "#6DB33F", "blue": "#58a6ff", "orange": "#f0883e",
    "yellow": "#e3b341", "red": "#f85149", "pink": "#db61a2", "coffee": "#c69c6d",
}
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"

BASE_CSS = f"""
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ fill-opacity: 0; }} }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .35; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


# ---------------------------------------------------------------- helpers ---

@lru_cache(maxsize=None)
def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "profile-assets"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def prefix_ids(svg: str, prefix: str) -> str:
    """Make ids unique so several inlined icons can share one document."""
    for ident in set(re.findall(r'id="([^"]+)"', svg)):
        svg = (svg.replace(f'id="{ident}"', f'id="{prefix}{ident}"')
                  .replace(f"url(#{ident})", f"url(#{prefix}{ident})")
                  .replace(f'href="#{ident}"', f'href="#{prefix}{ident}"'))
    return svg


def first_path(svg: str) -> str:
    return re.search(r'<path[^>]*\sd="([^"]+)"', svg).group(1)


def all_paths(svg: str) -> str:
    return " ".join(re.findall(r'<path[^>]*\sd="([^"]+)"', svg))


def panel(w: int, h: int, body: str, *, label: str, css: str = "", defs: str = "",
          under: str = "", glows=((C["dotnet"], .42, .08, 0), (C["spring"], .26, .96, 1))) -> str:
    gdefs, glayers = "", ""
    for i, (col, op, cx, cy) in enumerate(glows):
        gdefs += (f'<radialGradient id="glow{i}" cx="{cx}" cy="{cy}" r="0.6">'
                  f'<stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
                  f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
        glayers += f'<rect width="{w}" height="{h}" fill="url(#glow{i})"/>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['bg0']}"/><stop offset="1" stop-color="{C['bg1']}"/></linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C['purple']}"/><stop offset="1" stop-color="{C['green']}"/></linearGradient>
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="16"/></clipPath>
    {gdefs}{defs}
  </defs>
  <style>{BASE_CSS}{css}</style>
  <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>{glayers}{under}
    <rect x="0" y="{h - 3}" width="{w}" height="3" fill="url(#accent)"/>
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{C['border']}"/>
{body}
</svg>
"""


def chrome(w: int, title: str) -> str:
    """macOS-style window bar for the project illustrations."""
    dots = "".join(f'<circle cx="{22 + 16 * i}" cy="20" r="5" fill="{c}" opacity=".9"/>'
                   for i, c in enumerate((C["red"], C["yellow"], C["green"])))
    return (f'<g>{dots}<text class="mono" x="{w / 2}" y="24" font-size="12" fill="{C["muted"]}" '
            f'text-anchor="middle">{escape(title)}</text>'
            f'<line x1="1" y1="38.5" x2="{w - 1}" y2="38.5" stroke="{C["border"]}"/></g>')


def prompt(x: float, y: float, command: str, size: int = 15) -> str:
    return (f'<text class="mono" x="{x}" y="{y}" font-size="{size}">'
            f'<tspan fill="{C["green"]}">duong</tspan><tspan fill="{C["muted"]}">@github</tspan>'
            f'<tspan fill="{C["soft"]}">:~$ </tspan><tspan fill="{C["text"]}">{escape(command)}</tspan></text>')


def check(x: float, y: float, color: str, s: float = 1) -> str:
    return (f'<path transform="translate({x} {y}) scale({s})" d="M1 5.5 4 8.5 10 2" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def write(name: str, svg: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"assets/{name}: {len(svg.encode()) / 1024:.1f} KiB")


# ----------------------------------------------------------------- banner ---

def banner() -> str:
    W, H = 1000, 260
    rnd = random.Random(42)
    cols, rows, size, gap = 14, 7, 15, 5
    x0 = W - 40 - cols * (size + gap) + gap
    y0 = (H - rows * (size + gap) + gap) // 2
    palette = ["#6DB33F", "#3fb950", "#2ea043", "#8957e5", "#512BD4", "#a371f7"]
    cells = []
    for c in range(cols):
        for r in range(rows):
            x, y = x0 + c * (size + gap), y0 + r * (size + gap)
            if rnd.random() < 0.28:
                cells.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="#30363d" opacity=".55"/>')
                continue
            fill, op = rnd.choice(palette), round(0.35 + 0.65 * rnd.random(), 2)
            delay = -round(c * 0.22 + r * 0.12, 2)  # a diagonal wave of light
            cells.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{fill}" '
                         f'opacity="{op}" class="w" style="animation-delay:{delay}s"/>')

    taglines = [
        "Ho Chi Minh City, Vietnam · open to fresher roles",
        "Shipping ASP.NET Core and Spring Boot backends",
        "Building ENG-LMS for my English tutor",
        "React + TypeScript up front, PostgreSQL underneath",
    ]
    period, slot = 16, 16 / len(taglines)
    tags = []
    for i, line in enumerate(taglines):
        delay = -((period - i * slot) % period) - 0.7
        tags.append(
            f'<g class="tag" style="animation-delay:{delay:.2f}s" opacity="{1 if i == 0 else 0}">'
            f'<text class="mono" x="56" y="210" font-size="15"><tspan fill="{C["purple"]}">&gt;</tspan>'
            f'<tspan fill="{C["muted"]}"> {escape(line)} </tspan><tspan class="blink" fill="{C["green"]}">█</tspan></text></g>')

    css = """
    .w { animation: wave 4s ease-in-out infinite; }
    @keyframes wave { 0%, 100% { opacity: .3; } 50% { opacity: 1; } }
    .tag { animation: tag 16s ease-in-out infinite; }
    @keyframes tag {
      0% { opacity: 0; transform: translateY(8px); }
      4%, 22% { opacity: 1; transform: none; }
      25%, 100% { opacity: 0; transform: translateY(-8px); }
    }
    .sweep { animation: sweep 9s ease-in-out infinite; }
    @keyframes sweep { 0% { transform: translateX(0); } 55%, 100% { transform: translateX(1400px); } }
"""
    defs = ('<linearGradient id="sweepg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    body = f"""  {prompt(56, 72, "whoami", 16)}
  <text class="sans" x="54" y="132" font-size="50" font-weight="700" fill="#f0f6fc" letter-spacing="-0.5">Chau Thai Duong</text>
  <text class="sans" x="56" y="170" font-size="21" fill="{C['soft']}">Fresher Developer <tspan fill="{C['dim']}">·</tspan> .NET <tspan fill="{C['dim']}">·</tspan> Java <tspan fill="{C['dim']}">·</tspan> Full-stack</text>
  {''.join(tags)}
  <g>{''.join(cells)}</g>"""
    return panel(W, H, body, label="Chau Thai Duong, Fresher Developer: .NET, Java, Full-stack", css=css,
                 defs=defs, under=f'<rect class="sweep" x="-200" y="0" width="180" height="{H}" fill="url(#sweepg)"/>')


# ------------------------------------------------------------- tech stack ---

def icon(kind: str, ref, x: float, y: float, s: int, uid: str) -> str:
    """One 48px icon tile: a skillicon, or a custom tile in the same style."""
    if kind == "sk":
        svg = fetch(SKILLICONS.format(ref))
        svg = re.sub(r"<\?xml[^>]*>", "", svg).strip()
        svg = re.sub(r'<svg width="\d+" height="\d+"', f'<svg x="{x}" y="{y}" width="{s}" height="{s}"', svg, count=1)
        return prefix_ids(svg, uid)
    if kind == "si":
        name, color = ref
        inner = (f'<g transform="translate(48 48) scale(6.667)"><path d="{first_path(fetch(SIMPLE_ICONS.format(name)))}" '
                 f'fill="{color}"/></g>')
    elif kind == "db":
        inner = ('<g transform="translate(40 40) scale(7.333)"><path fill="{}" d="M12 2C7 2 4 3.6 4 5.5v13C4 20.4 7 22 12 22s8-1.6 8-3.5v-13'
                 'C20 3.6 17 2 12 2zm0 2c3.9 0 6 1.1 6 1.5S15.9 7 12 7 6 5.9 6 5.5 8.1 4 12 4zM6 8.1C7.5 8.7 9.6 9 12 9s4.5-.3 6-.9V12'
                 'c0 .4-2.1 1.5-6 1.5S6 12.4 6 12zm0 6.5c1.5.6 3.6.9 6 .9s4.5-.3 6-.9v3.9c0 .4-2.1 1.5-6 1.5s-6-1.1-6-1.5z"/></g>').format(ref)
    elif kind == "txt":
        text, color = ref
        inner = (f'<text x="128" y="160" text-anchor="middle" font-family="{MONO}" font-weight="700" '
                 f'font-size="{100 if len(text) <= 2 else 88}" fill="{color}">{escape(text)}</text>')
    elif kind == "signalr":
        inner = (f'<g fill="none" stroke="{C["purple"]}" stroke-width="14" stroke-linecap="round">'
                 '<path class="sig1" d="M96 92a50 50 0 0 0 0 72"/><path class="sig1" d="M160 92a50 50 0 0 1 0 72"/>'
                 '<path class="sig2" d="M70 66a88 88 0 0 0 0 124"/><path class="sig2" d="M186 66a88 88 0 0 1 0 124"/></g>'
                 f'<circle cx="128" cy="128" r="18" fill="{C["purple"]}"/>')
    else:
        raise ValueError(kind)
    return (f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="0 0 256 256">'
            f'<rect width="256" height="256" rx="60" fill="#242938"/>{inner}</svg>')


STACK = [
    ("Languages", C["purple"], [("sk", "cs", "C#"), ("sk", "java", "Java"), ("sk", "ts", "TypeScript"),
                                ("sk", "js", "JavaScript"), ("db", C["blue"], "SQL"), ("sk", "bash", "Bash")]),
    ("Backend", C["spring"], [("sk", "dotnet", "ASP.NET Core"), ("txt", ("EF", "#9b7cf6"), "EF Core"),
                              ("sk", "spring", "Spring Boot"), ("si", ("hibernate", "#BCAE79"), "Hibernate"),
                              ("signalr", None, "SignalR"), ("txt", ("{}", C["green"]), "REST APIs")]),
    ("Frontend", C["blue"], [("sk", "react", "React"), ("sk", "vite", "Vite"), ("sk", "tailwind", "Tailwind"),
                             ("sk", "bootstrap", "Bootstrap"), ("sk", "html", "HTML5"), ("sk", "css", "CSS")]),
    ("Databases", C["orange"], [("db", "#E8453C", "SQL Server"), ("sk", "postgres", "PostgreSQL"),
                                ("sk", "mongodb", "MongoDB"), ("sk", "sqlite", "SQLite")]),
    ("Mobile", C["green"], [("si", ("android", "#3DDC84"), "Android SDK"), ("sk", "androidstudio", "Android Studio"),
                            ("si", ("materialdesign", "#e6edf3"), "Material"), ("sk", "gradle", "Gradle")]),
    ("DevOps & tools", C["pink"], [("sk", "git", "Git"), ("sk", "githubactions", "Actions"), ("sk", "gitlab", "GitLab"),
                                   ("sk", "docker", "Docker"), ("si", ("podman", "#C9A3E6"), "Podman"),
                                   ("sk", "linux", "Linux"), ("sk", "postman", "Postman")]),
]


def tech_stack() -> str:
    W, box_w, box_h, gap = 1000, 458, 136, 18
    xs, y0 = (32, 32 + box_w + 20), 74
    H = y0 + 3 * box_h + 2 * gap + 30
    parts, n = [], 0
    for idx, (title, color, items) in enumerate(STACK):
        bx, by = xs[idx % 2], y0 + (idx // 2) * (box_h + gap)
        step = min(100, (box_w - 40) / len(items))
        parts.append(f'<rect x="{bx}" y="{by}" width="{box_w}" height="{box_h}" rx="12" fill="{C["card"]}" '
                     f'fill-opacity=".85" stroke="{C["border"]}"/>')
        parts.append(f'<circle class="pulse" style="animation-delay:{-idx * .4}s" cx="{bx + 24}" cy="{by + 24}" r="4.5" fill="{color}"/>')
        parts.append(f'<text class="mono" x="{bx + 36}" y="{by + 28.5}" font-size="12" letter-spacing="1.5" '
                     f'fill="{C["soft"]}">{escape(title.upper())}</text>')
        for i, (kind, ref, name) in enumerate(items):
            cx = bx + 20 + step * (i + 0.5)
            tile = icon(kind, ref, cx - 24, by + 44, 48, f"i{n}-")
            parts.append(f'<g class="f" style="animation-delay:{-n * 0.27:.2f}s">{tile}</g>'
                         f'<text class="sans" x="{cx}" y="{by + 114}" font-size="11.5" fill="{C["muted"]}" '
                         f'text-anchor="middle">{escape(name)}</text>')
            n += 1
    css = """
    .f { animation: float 3.6s ease-in-out infinite; }
    @keyframes float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
    .sig1 { animation: sig 1.8s ease-in-out infinite; }
    .sig2 { animation: sig 1.8s ease-in-out -.9s infinite; }
    @keyframes sig { 0%, 100% { opacity: 1; } 50% { opacity: .25; } }
"""
    body = (f'  {prompt(34, 46, "cat ~/stack.yml")}\n'
            f'  <text class="sans" x="{W - 34}" y="46" font-size="13" fill="{C["dim"]}" text-anchor="end">'
            f'what I build with, day to day</text>\n  ' + "\n  ".join(parts))
    label = "Tech stack. " + " ".join(f"{t}: {', '.join(i[2] for i in items)}." for t, _, items in STACK)
    return panel(W, H, body, label=label, css=css)


# ---------------------------------------------------------- project heroes ---

HERO_W, HERO_H = 480, 250


def hero_coffee() -> str:
    W = HERO_W
    steam = "".join(
        f'<path class="steam" style="animation-delay:{-i}s" d="M{x} 104 q-8 -10 0 -20 q8 -10 0 -20" fill="none" '
        f'stroke="{C["muted"]}" stroke-width="4" stroke-linecap="round" opacity=".5"/>'
        for i, x in enumerate((80, 96, 112)))
    cup = f"""
  {steam}
  <ellipse cx="96" cy="206" rx="62" ry="10" fill="{C['border']}"/>
  <path d="M138 130 q26 2 22 24 q-3 15 -26 15" fill="none" stroke="#e6edf3" stroke-width="8" stroke-linecap="round"/>
  <path d="M54 118 L138 118 L131 176 Q129 196 111 196 L81 196 Q63 196 61 176 Z" fill="#e6edf3"/>
  <ellipse cx="96" cy="118" rx="42" ry="8.5" fill="#6f4e37"/>
  <path d="M96 124 c-6 -6 -14 -2 -10 3 l10 6 l10 -6 c4 -5 -4 -9 -10 -3 z" fill="{C['coffee']}" opacity=".9"/>
  <path d="M66 150 h60" stroke="{C['violet']}" stroke-width="5" stroke-linecap="round" opacity=".6"/>"""

    lanes = [("QUEUED", C["orange"]), ("MAKING", C["blue"]), ("READY", C["green"])]
    lx0, lw, lgap = 186, 86, 11
    kds = []
    for i, (name, col) in enumerate(lanes):
        x = lx0 + i * (lw + lgap)
        kds.append(f'<circle cx="{x + 8}" cy="61" r="4" fill="{col}"/>'
                   f'<text class="mono" x="{x + 17}" y="65" font-size="10.5" letter-spacing="1" fill="{C["soft"]}">{name}</text>'
                   f'<rect x="{x}" y="74" width="{lw}" height="124" rx="8" fill="{C["card"]}" stroke="{C["border"]}"/>')

    def ticket(x, y, num, item, col, cls=""):
        return (f'<g {cls}><rect x="{x}" y="{y}" width="74" height="38" rx="6" fill="{C["raised"]}" stroke="{C["border"]}"/>'
                f'<rect class="stripe" x="{x}" y="{y}" width="4" height="38" rx="2" fill="{col}"/>'
                f'<text class="mono" x="{x + 11}" y="{y + 15}" font-size="10" font-weight="700" fill="{C["text"]}">{num}</text>'
                f'<text class="sans" x="{x + 11}" y="{y + 30}" font-size="10.5" fill="{C["muted"]}">{escape(item)}</text></g>')

    kds.append(ticket(lx0 + 6, 130, "#043", "Peach tea", C["orange"]))
    kds.append(ticket(lx0 + 6 + lw + lgap, 130, "#039", "Cold brew", C["blue"]))
    kds.append(ticket(lx0 + 6 + 2 * (lw + lgap), 130, "#037", "Croissant", C["green"]))
    kds.append(ticket(lx0 + 6, 84, "#042", "Latte · L", C["orange"], 'class="tk"'))

    chips = f"""
  <rect x="186" y="208" width="140" height="24" rx="12" fill="{C['raised']}" stroke="{C['border']}"/>
  <text class="mono" x="256" y="224" font-size="11" fill="{C['text']}" text-anchor="middle">Total 85.000 ₫</text>
  <rect x="334" y="208" width="126" height="24" rx="12" fill="#12261a" stroke="#2ea04366"/>
  <circle class="pulse" cx="350" cy="220" r="4" fill="{C['green']}"/>
  <text class="mono" x="361" y="224" font-size="11" fill="{C['green']}">VietQR paid</text>"""
    css = f"""
    .steam {{ animation: steam 3s ease-out infinite; }}
    @keyframes steam {{ 0% {{ opacity: 0; transform: translateY(6px); }} 30% {{ opacity: .85; }} 100% {{ opacity: 0; transform: translateY(-16px); }} }}
    .tk {{ animation: tk 7s ease-in-out infinite; }}
    @keyframes tk {{
      0%, 22% {{ transform: translateX(0); opacity: 1; }}
      32%, 54% {{ transform: translateX({lw + lgap}px); }}
      64%, 86% {{ transform: translateX({2 * (lw + lgap)}px); opacity: 1; }}
      93% {{ transform: translateX({2 * (lw + lgap)}px); opacity: 0; }}
      94% {{ transform: translateX(0); opacity: 0; }}
      100% {{ transform: translateX(0); opacity: 1; }}
    }}
    .tk .stripe {{ animation: stripe 7s ease-in-out infinite; }}
    @keyframes stripe {{ 0%, 27% {{ fill: {C['orange']}; }} 32%, 59% {{ fill: {C['blue']}; }} 64%, 100% {{ fill: {C['green']}; }} }}
"""
    body = f"  {chrome(W, 'coffee-pos — counter · kitchen display')}{cup}\n  {''.join(kds)}{chips}"
    return panel(W, HERO_H, body, label="Coffee POS: a kitchen display moving an order from queued to making to ready",
                 css=css, glows=((C["coffee"], .22, .1, .7), (C["dotnet"], .25, 1, 0)))


def hero_lms() -> str:
    W = HERO_W
    rows = [("08:00", "M", C["violet"], "Minh", "IELTS Speaking · lesson 12"),
            ("14:30", "L", C["blue"], "Lan", "TOEIC Part 5 · homework review"),
            ("19:00", "A", C["orange"], "An", "Grammar · tenses check-in")]
    parts = [f'<text class="sans" x="22" y="62" font-size="14" font-weight="700" fill="{C["text"]}">Today '
             f'<tspan font-weight="400" fill="{C["muted"]}">· 3 lessons</tspan></text>',
             f'<rect class="hl" x="18" y="74" width="288" height="44" rx="9" fill="{C["violet"]}" fill-opacity=".14" '
             f'stroke="{C["purple"]}" stroke-width="1.5"/>']
    for i, (time, ini, col, name, topic) in enumerate(rows):
        y = 74 + i * 52
        parts.append(f'<rect x="22" y="{y + 4}" width="280" height="36" rx="7" fill="{C["card"]}" stroke="{C["border"]}"/>'
                     f'<text class="mono" x="34" y="{y + 26}" font-size="11" fill="{C["muted"]}">{time}</text>'
                     f'<circle cx="94" cy="{y + 22}" r="12" fill="{col}"/>'
                     f'<text class="sans" x="94" y="{y + 26}" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">{ini}</text>'
                     f'<text class="sans" x="114" y="{y + 19}" font-size="12" font-weight="600" fill="{C["text"]}">{name}</text>'
                     f'<text class="sans" x="114" y="{y + 33}" font-size="10.5" fill="{C["muted"]}">{escape(topic)}</text>')
    circ = 2 * 3.14159 * 34
    off = circ * (1 - .72)
    ring = f"""
  <text class="mono" x="392" y="64" font-size="10.5" letter-spacing="1" fill="{C['soft']}" text-anchor="middle">HOMEWORK</text>
  <circle cx="392" cy="116" r="34" fill="none" stroke="{C['raised']}" stroke-width="9"/>
  <circle class="ring" cx="392" cy="116" r="34" fill="none" stroke="url(#accent)" stroke-width="9" stroke-linecap="round"
          stroke-dasharray="{circ:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 392 116)"/>
  <text class="sans" x="392" y="122" font-size="19" font-weight="700" fill="{C['text']}" text-anchor="middle">72%</text>
  <text class="sans" x="392" y="168" font-size="11" fill="{C['muted']}" text-anchor="middle">done this week</text>
  <g class="pop"><rect x="334" y="184" width="116" height="24" rx="12" fill="#12261a" stroke="#2ea04366"/>
  {check(346, 191, C['green'])}<text class="mono" x="362" y="200" font-size="11" fill="{C['green']}">3 graded</text></g>"""
    css = f"""
    .hl {{ animation: hl 9s ease-in-out infinite; }}
    @keyframes hl {{ 0%, 28% {{ transform: translateY(0); }} 33%, 61% {{ transform: translateY(52px); }}
                     66%, 94% {{ transform: translateY(104px); }} 100% {{ transform: translateY(0); }} }}
    .ring {{ animation: ring 8s ease-out -3s infinite; }}
    @keyframes ring {{ 0% {{ stroke-dashoffset: {circ:.1f}; }} 25%, 92% {{ stroke-dashoffset: {off:.1f}; }} 100% {{ stroke-dashoffset: {circ:.1f}; }} }}
    .pop {{ animation: pop 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes pop {{ 0%, 70%, 100% {{ transform: scale(1); }} 80% {{ transform: scale(1.08); }} }}
"""
    body = f"  {chrome(W, 'eng-lms — tutor workspace')}\n  {''.join(parts)}{ring}"
    return panel(W, HERO_H, body, label="ENG-LMS: the tutor's Today view with lessons and homework progress",
                 css=css, glows=((C["violet"], .30, .1, .1), (C["spring"], .22, 1, 1)))


def hero_chat() -> str:
    W = HERO_W
    heart = (f'<path d="M6 10.5 1.8 6.4a2.6 2.6 0 0 1 3.7-3.7L6 3.2l.5-.5a2.6 2.6 0 0 1 3.7 3.7Z" fill="{C["red"]}"/>')
    body = f"""  {chrome(W, 'messaging-app — real-time chat')}
  <circle class="ripple" cx="46" cy="72" r="4.5" fill="none" stroke="{C['green']}" stroke-width="2"/>
  <circle cx="36" cy="62" r="14" fill="{C['blue']}"/>
  <text class="sans" x="36" y="67" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">L</text>
  <circle cx="46" cy="72" r="4.5" fill="{C['green']}" stroke="{C['bg0']}" stroke-width="2"/>
  <text class="sans" x="60" y="59" font-size="13.5" font-weight="700" fill="{C['text']}">Lan</text>
  <text class="sans" x="60" y="74" font-size="11" fill="{C['green']}">online</text>
  <rect x="352" y="50" width="110" height="24" rx="12" fill="{C['raised']}" stroke="{C['border']}"/>
  <g fill="none" stroke="{C['purple']}" stroke-width="1.8" stroke-linecap="round">
    <path class="w1" d="M366 57 a7 7 0 0 0 0 10"/><path class="w2" d="M362 54 a11 11 0 0 0 0 16"/>
    <path class="w1" d="M372 57 a7 7 0 0 1 0 10"/><path class="w2" d="M376 54 a11 11 0 0 1 0 16"/>
  </g>
  <circle cx="369" cy="62" r="2.2" fill="{C['purple']}"/>
  <text class="mono" x="384" y="66" font-size="10.5" fill="{C['soft']}">SignalR live</text>
  <line x1="1" y1="88.5" x2="{W - 1}" y2="88.5" stroke="{C['border']}" stroke-opacity=".6"/>

  <rect x="20" y="100" width="164" height="30" rx="15" fill="{C['raised']}"/>
  <text class="sans" x="36" y="119" font-size="12.5" fill="{C['text']}">Did the build pass?</text>

  <rect x="262" y="136" width="198" height="30" rx="15" fill="{C['violet']}"/>
  <text class="sans" x="278" y="155" font-size="12.5" fill="#fff">All green, merging now</text>
  <g class="seen">{check(376, 172, C['muted'], .85)}{check(381, 172, C['muted'], .85)}</g>
  <text class="mono" x="460" y="181" font-size="10" fill="{C['muted']}" text-anchor="end">Seen 21:04</text>

  <rect x="20" y="172" width="96" height="30" rx="15" fill="{C['raised']}"/>
  <text class="sans" x="36" y="191" font-size="12.5" fill="{C['text']}">Ship it!</text>
  <g class="react"><rect x="92" y="192" width="38" height="20" rx="10" fill="{C['border']}" stroke="{C['bg0']}" stroke-width="2"/>
  <g transform="translate(99 196)">{heart}</g><text class="sans" x="114" y="206" font-size="10.5" fill="{C['text']}">2</text></g>

  <rect x="20" y="214" width="58" height="24" rx="12" fill="{C['raised']}"/>
  {''.join(f'<circle class="dot" style="animation-delay:{i * .18}s" cx="{37 + i * 12}" cy="226" r="3.5" fill="{C["muted"]}"/>' for i in range(3))}
  <text class="sans" x="88" y="230" font-size="11" fill="{C['dim']}">Lan is typing…</text>"""
    css = f"""
    .dot {{ animation: bounce 1.2s ease-in-out infinite; }}
    @keyframes bounce {{ 0%, 60%, 100% {{ transform: translateY(0); }} 30% {{ transform: translateY(-4px); }} }}
    .ripple {{ animation: ripple 2.2s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes ripple {{ 0% {{ transform: scale(1); opacity: .9; }} 100% {{ transform: scale(3); opacity: 0; }} }}
    .seen path {{ animation: seen 4s ease-in-out infinite; }}
    @keyframes seen {{ 0%, 35% {{ stroke: {C['muted']}; }} 45%, 100% {{ stroke: {C['blue']}; }} }}
    .react {{ animation: pop 4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes pop {{ 0%, 75%, 100% {{ transform: scale(1); }} 85% {{ transform: scale(1.18); }} }}
    .w1 {{ animation: sig 1.6s ease-in-out infinite; }}
    .w2 {{ animation: sig 1.6s ease-in-out -.8s infinite; }}
    @keyframes sig {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .2; }} }}
"""
    return panel(W, HERO_H, body, label="Real-time messaging app: a live chat with read receipts, reactions and a typing indicator",
                 css=css, glows=((C["blue"], .22, .05, .2), (C["violet"], .30, 1, 1)))


def hero_parking() -> str:
    W = HERO_W
    plate = "51A-123.45"
    slots = []
    for i in range(8):
        x = 284 + i * 15
        taken = i not in (2, 5)
        cls = ' class="slot"' if i == 6 else ""
        slots.append(f'<rect{cls} x="{x}" y="180" width="11" height="20" rx="2.5" '
                     f'fill="{C["violet"] if taken else "none"}" fill-opacity=".8" stroke="{C["purple"] if taken else C["green"]}"/>')
    body = f"""  {chrome(W, 'smart-parking — gate 01')}
  <rect x="16" y="50" width="250" height="184" rx="10" fill="#0a0e13" stroke="{C['border']}"/>
  <text class="mono" x="28" y="68" font-size="10" fill="{C['muted']}">CAM 01</text>
  <circle class="rec" cx="78" cy="64.5" r="4" fill="{C['red']}"/>
  <text class="mono" x="86" y="68" font-size="10" fill="{C['red']}">REC</text>
  <ellipse cx="141" cy="214" rx="86" ry="7" fill="#000" opacity=".5"/>
  <path d="M66 208 L66 166 Q66 146 86 142 L104 112 Q110 102 124 102 L158 102 Q172 102 178 112 L196 142 Q216 146 216 166 L216 208 Z"
        fill="#2b3440" stroke="#3d4757" stroke-width="1.5"/>
  <path d="M112 114 Q116 108 126 108 L156 108 Q166 108 170 114 L184 140 L98 140 Z" fill="#1a2230" stroke="#3d4757"/>
  <ellipse cx="88" cy="160" rx="12" ry="6" fill="{C['yellow']}" opacity=".9"/>
  <ellipse cx="194" cy="160" rx="12" ry="6" fill="{C['yellow']}" opacity=".9"/>
  <rect x="116" y="150" width="50" height="9" rx="3" fill="#1a2230"/>
  <rect x="106" y="171" width="70" height="22" rx="3" fill="#e6edf3" stroke="#0d1117"/>
  <text class="mono" x="141" y="186" font-size="10" font-weight="700" fill="#0d1117" text-anchor="middle">{plate}</text>
  <g class="box" fill="none" stroke="{C['green']}" stroke-width="2.5" stroke-linecap="round">
    <path d="M98 175 v-10 h10"/><path d="M174 165 h10 v10"/><path d="M184 189 v10 h-10"/><path d="M108 199 h-10 v-10"/>
  </g>
  <rect x="98" y="152" width="64" height="12" rx="3" fill="{C['green']}"/>
  <text class="mono" x="103" y="161" font-size="8.5" font-weight="700" fill="#0d1117">plate 0.97</text>
  <rect class="scan" x="100" y="167" width="82" height="2" fill="{C['green']}" opacity=".85"/>

  <text class="mono" x="284" y="66" font-size="10.5" letter-spacing="1" fill="{C['soft']}">DETECTED</text>
  <rect x="284" y="76" width="122" height="34" rx="5" fill="#e6edf3"/>
  <text class="mono" x="345" y="99" font-size="16" font-weight="700" fill="#0d1117" text-anchor="middle">{plate}</text>
  <rect x="414" y="82" width="46" height="22" rx="11" fill="#12261a" stroke="#2ea04366"/>
  <text class="mono" x="437" y="97" font-size="11" fill="{C['green']}" text-anchor="middle">97%</text>
  <text class="sans" x="284" y="134" font-size="12.5" fill="{C['text']}">Car · monthly pass</text>
  <text class="sans" x="284" y="152" font-size="11" fill="{C['muted']}">In 07:42 · slot B-07</text>
  <text class="mono" x="284" y="173" font-size="9.5" letter-spacing="1" fill="{C['dim']}">LOT B</text>
  {''.join(slots)}
  <rect x="448" y="204" width="10" height="32" rx="2" fill="{C['muted']}"/>
  <g class="arm">
    <line x1="353" y1="210" x2="451" y2="210" stroke="{C['red']}" stroke-width="7" stroke-linecap="round"/>
    <line x1="357" y1="210" x2="447" y2="210" stroke="#e6edf3" stroke-width="7" stroke-dasharray="10 10"/>
  </g>
  <circle cx="453" cy="210" r="5" fill="{C['soft']}"/>"""
    css = """
    .scan { animation: scan 1.8s ease-in-out infinite alternate; }
    @keyframes scan { from { transform: translateY(0); } to { transform: translateY(26px); } }
    .box { animation: boxp 1.8s ease-in-out infinite; }
    @keyframes boxp { 0%, 100% { opacity: 1; } 50% { opacity: .45; } }
    .rec { animation: rec 1.2s steps(1) infinite; }
    @keyframes rec { 50% { opacity: 0; } }
    .arm { transform-origin: 453px 210px; animation: arm 6s ease-in-out infinite; }
    @keyframes arm { 0%, 30% { transform: rotate(0); } 42%, 72% { transform: rotate(70deg); } 84%, 100% { transform: rotate(0); } }
    .slot { animation: slot 6s ease-in-out infinite; }
    @keyframes slot { 0%, 72% { fill-opacity: 0; } 80%, 100% { fill-opacity: .8; } }
"""
    return panel(W, HERO_H, body, label="Smart Parking System: a camera reads a licence plate and the gate opens",
                 css=css, glows=((C["green"], .20, .2, .3), (C["dotnet"], .30, 1, 1)))


def hero_experience() -> str:
    """Internship: the owner's part, told in pictures. The toolchain and the iris SDK
    feed an Android app; the app runs its verify flow on a phone; the build goes out
    to real devices.

    The owner built an Android app and integrated the company's iris SDK into it,
    so the scene shows the app side only, never recognition internals (D7, D10).
    The section's text sits under the image, so the image carries almost no words.

    * background: the banner's tile grid, faint, with a slow light wave;
    * left: Java, Android, Android Studio and Git icons plus an "iris SDK" pill,
      joined to the phone by curved links with pulses flowing in (ambient);
    * centre: the app goes "Scan iris" → capturing → "Verified" with Material's
      shared-axis transition (fade + small slide, standard easing); its step bar
      advances, and soft rings spread from the viewfinder while it captures;
    * around the phone: four integration calls light up as the flow reaches them;
    * right: after "Verified", pulses carry the build to three devices; a test
      scan sweeps each screen and a check pops ("tested on real devices").

    One 10 s story loop; base attributes are the final state ("Verified", every
    call lit, every device checked) and the shared delay of -8 s (80 %) starts
    inside that hold.
    """
    W, H = 1000, 300
    T, D = 10, -8
    ease = "cubic-bezier(.2, 0, 0, 1)"          # Material 3 "standard" easing
    loop = f"{T}s {ease} {D}s infinite"
    css, defs = [], []

    def kf(name, stops):
        return f"@keyframes {name} {{ " + " ".join(f"{k} {{ {v} }}" for k, v in stops) + " }"

    def bezier(p0, p1, p2, p3):
        d = f"M{p0[0]} {p0[1]} C{p1[0]} {p1[1]} {p2[0]} {p2[1]} {p3[0]} {p3[1]}"
        pts = [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * e
                     for a, b, c, e in zip(p0, p1, p2, p3)) for t in (i / 100 for i in range(101))]
        return d, sum(math.dist(pts[i], pts[i + 1]) for i in range(100))

    def eye_outline(cx, cy, s, color, width=2):
        return (f'<path d="M{cx - s} {cy} Q{cx} {cy - s} {cx + s} {cy} Q{cx} {cy + s} {cx - s} {cy} Z" fill="none" '
                f'stroke="{color}" stroke-width="{width}"/><circle cx="{cx}" cy="{cy}" r="{s * .32:.1f}" fill="none" '
                f'stroke="{color}" stroke-width="{width}"/>')

    # ---- phone -------------------------------------------------------------------------
    px, py, pw, ph = 432, 42, 136, 240
    sx, sy, sw, sh = px + 7, py + 8, pw - 14, ph - 16
    mid, vy, vr = px + pw / 2, py + 8 + 112, 38          # viewfinder centre and radius
    ring_c = 2 * math.pi * vr

    def screen(anim, inner, visible):
        return (f'<g class="scr" style="animation-name: {anim}"{"" if visible else " opacity=\"0\""}>'
                f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{C["bg1"]}"/>{inner}</g>')

    corners = "".join(f'<path d="M{mid + dx * (vr + 8)} {vy + dy * (vr + 8 - 10)} v{dy * 10} h{-dx * 10}" fill="none" '
                      f'stroke="{C["soft"]}" stroke-opacity=".6" stroke-width="2" stroke-linecap="round"/>'
                      for dx in (-1, 1) for dy in (-1, 1))
    photo_eye = (f'<path d="M{mid - 27} {vy} Q{mid} {vy - 25} {mid + 27} {vy} Q{mid} {vy + 25} {mid - 27} {vy} Z" '
                 f'fill="#454c55" stroke="{C["muted"]}" stroke-width="1.2"/>'
                 f'<circle cx="{mid}" cy="{vy}" r="10" fill="#6e7681"/><circle cx="{mid}" cy="{vy}" r="4" fill="#05070a"/>'
                 f'<circle cx="{mid + 2}" cy="{vy - 2}" r="1.4" fill="#fff"/>')
    ty, by = sy + 172, sy + 182                            # hint text, button
    a = screen("sA", f"""
    <circle cx="{mid}" cy="{vy}" r="{vr}" fill="{C['blue']}" fill-opacity=".08" stroke="{C['blue']}" stroke-opacity=".5" stroke-dasharray="4 5"/>
    {eye_outline(mid, vy, 21, C['blue'], 2.2)}
    <text class="sans" x="{mid}" y="{ty}" font-size="10.5" fill="{C['muted']}" text-anchor="middle">Look at the camera</text>
    <rect x="{mid - 46}" y="{by}" width="92" height="26" rx="13" fill="{C['blue']}"/>
    <circle class="tap" cx="{mid}" cy="{by + 13}" r="13" fill="#fff" opacity="0"/>
    <text class="sans" x="{mid}" y="{by + 17.5}" font-size="11.5" font-weight="700" fill="{C['bg0']}" text-anchor="middle">Scan iris</text>""", False)
    b = screen("sB", f"""
    <circle cx="{mid}" cy="{vy}" r="{vr}" fill="#0a0e13"/>
    {photo_eye}
    <circle cx="{mid}" cy="{vy}" r="{vr}" fill="none" stroke="{C['raised']}" stroke-width="3.5"/>
    <circle class="cap" cx="{mid}" cy="{vy}" r="{vr}" fill="none" stroke="{C['blue']}" stroke-width="3.5" stroke-linecap="round"
            stroke-dasharray="{ring_c:.1f}" transform="rotate(-90 {mid} {vy})"/>
    <text class="sans" x="{mid}" y="{ty}" font-size="10.5" fill="{C['muted']}" text-anchor="middle">Hold still…</text>
    <rect x="{mid - 46}" y="{by}" width="92" height="26" rx="13" fill="{C['raised']}"/>
    <text class="sans" x="{mid}" y="{by + 17.5}" font-size="11.5" font-weight="700" fill="{C['muted']}" text-anchor="middle">Capturing</text>""", False)
    c = screen("sC", f"""
    <circle cx="{mid}" cy="{vy}" r="{vr - 4}" fill="#12261a" stroke="{C['green']}" stroke-width="2.5"/>
    {check(mid - 15.5, vy - 11, C['green'], 2.8)}
    <text class="sans" x="{mid}" y="{ty}" font-size="14" font-weight="700" fill="{C['text']}" text-anchor="middle">Verified</text>
    <rect x="{mid - 46}" y="{by}" width="92" height="26" rx="13" fill="none" stroke="{C['blue']}"/>
    <text class="sans" x="{mid}" y="{by + 17.5}" font-size="11.5" font-weight="700" fill="{C['blue']}" text-anchor="middle">Continue</text>""", True)
    # shared chrome on top of the screens: status bar, app bar, step bar, viewfinder brackets
    seg_w = 30
    segs = "".join(f'<rect x="{mid - 1.5 * seg_w - 4 + k * (seg_w + 4)}" y="{sy + 50}" width="{seg_w}" height="3" rx="1.5" fill="{C["raised"]}"/>'
                   f'<rect class="seg{k}" x="{mid - 1.5 * seg_w - 4 + k * (seg_w + 4)}" y="{sy + 50}" width="{seg_w}" height="3" rx="1.5" '
                   f'fill="{C["blue"]}"/>' for k in range(3))
    top = (f'<text class="mono" x="{sx + 12}" y="{sy + 16}" font-size="10" fill="{C["soft"]}">9:41</text>'
           + "".join(f'<rect x="{sx + sw - 36 + k * 4}" y="{sy + 13 - k * 2}" width="2.5" height="{3 + k * 2}" rx=".5" fill="{C["soft"]}"/>'
                     for k in range(3))
           + f'<rect x="{sx + sw - 21}" y="{sy + 8}" width="12" height="7" rx="1.5" fill="none" stroke="{C["soft"]}"/>'
             f'<rect x="{sx + sw - 19.5}" y="{sy + 9.5}" width="7" height="4" rx=".5" fill="{C["soft"]}"/>'
             f'<rect x="{mid - 17}" y="{sy + 6}" width="34" height="10" rx="5" fill="#05070a"/>'
             f'<path d="M{sx + 17} {sy + 33} l-5 -5 l5 -5 M{sx + 12} {sy + 28} h10" fill="none" stroke="{C["text"]}" '
             f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text class="sans" x="{sx + 30}" y="{sy + 32}" font-size="12.5" font-weight="700" fill="{C["text"]}">Verify identity</text>'
             f'{segs}{corners}'
             f'<rect x="{mid - 20}" y="{sy + sh - 7}" width="40" height="3" rx="1.5" fill="{C["muted"]}" fill-opacity=".6"/>')
    defs.append(f'<clipPath id="screen"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14"/></clipPath>'
                f'<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3d444d"/>'
                f'<stop offset=".5" stop-color="#1c2128"/><stop offset="1" stop-color="#3d444d"/></linearGradient>'
                f'<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/>'
                f'<stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<radialGradient id="shadow"><stop offset="0" stop-color="#000" stop-opacity=".55"/>'
                f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    phone = f"""
  <ellipse cx="{mid}" cy="{py + ph + 6}" rx="86" ry="9" fill="url(#shadow)"/>
  <rect x="{px - 2}" y="{py + 70}" width="3" height="28" rx="1.5" fill="#3d444d"/>
  <rect x="{px + pw - 1}" y="{py + 58}" width="3" height="44" rx="1.5" fill="#3d444d"/>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="22" fill="url(#metal)"/>
  <rect x="{px + 2}" y="{py + 2}" width="{pw - 4}" height="{ph - 4}" rx="20" fill="#05070a"/>
  <g clip-path="url(#screen)">{a}{b}{c}{top}
    <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#sheen)"/></g>"""

    # ---- integration calls around the phone ----------------------------------------------
    calls = [("sdk.init", 306, 48, 4), ("startCapture", 300, 252, 30), ("onResult", 580, 48, 58), ("showVerified", 580, 252, 62)]
    chips = []
    for k, (fn, x, y, at) in enumerate(calls):
        w = 26 + 6.6 * (len(fn) + 2)
        chips.append(f'<g class="call{k}"><rect x="{x}" y="{y}" width="{w:.0f}" height="22" rx="11" fill="{C["card"]}" '
                     f'stroke="{C["border"]}"/><circle class="dot{k}" cx="{x + 12}" cy="{y + 11}" r="3.5" fill="{C["green"]}"/>'
                     f'<text class="mono" x="{x + 21}" y="{y + 15}" font-size="11" fill="{C["soft"]}">'
                     f'<tspan fill="#d2a8ff">{fn}</tspan>()</text></g>')
        css.append(f".dot{k} {{ animation: dot{k} {loop}; }}"
                   + kf(f"dot{k}", [(f"0%, {at}%", f"fill: {C['dim']};"), (f"{at + 1}%, 95%", f"fill: {C['green']};"),
                                    ("99%, 100%", f"fill: {C['dim']};")])
                   + f".call{k} {{ animation: call{k} {loop}; transform-box: fill-box; transform-origin: center; }}"
                   + kf(f"call{k}", [(f"0%, {at}%", "opacity: .45; transform: scale(1);"), (f"{at + 1.5}%", "opacity: 1; transform: scale(1.08);"),
                                     (f"{at + 3}%, 95%", "opacity: 1; transform: scale(1);"), ("99%, 100%", "opacity: .45; transform: scale(1);")]))

    # ---- left: toolchain + iris SDK flowing into the app ----------------------------------
    eye_glyph = all_paths(fetch(OCTICONS.format("eye-24")))
    tiles = [(icon("sk", "java", 0, 0, 44, "ex0-"), 196, 82), (icon("sk", "androidstudio", 0, 0, 44, "ex1-"), 112, 122),
             (icon("sk", "git", 0, 0, 44, "ex2-"), 112, 200), (icon("si", ("android", "#3DDC84"), 0, 0, 44, "ex3-"), 196, 240)]
    left = []
    for i, (tile, tx, tcy) in enumerate(tiles):
        d, L = bezier((tx + 48, tcy), (tx + 150, tcy), (340, vy), (px - 4, vy))
        left.append(f'<path d="{d}" fill="none" stroke="{C["border"]}" stroke-width="1.5"/>'
                    f'<path class="pin{i}" d="{d}" fill="none" stroke="{C["purple"]}" stroke-width="2.5" stroke-linecap="round" '
                    f'stroke-dasharray="9 {L + 20:.0f}" stroke-dashoffset="{-L * (.2 + .15 * i):.0f}"/>'
                    f'<g transform="translate({tx} {tcy - 22})">{tile}</g>')
        css.append(f".pin{i} {{ animation: pin{i} 3.2s linear {-i * .8:.2f}s infinite; }}"
                   + kf(f"pin{i}", [("0%", "stroke-dashoffset: 9;"), ("100%", f"stroke-dashoffset: {-L:.0f};")]))
    d, L = bezier((272, vy), (330, vy), (380, vy), (px - 4, vy))
    left.append(f'<path class="sdkl" d="{d}" fill="none" stroke="{C["blue"]}" stroke-width="2" stroke-opacity=".6"/>'
                f'<path class="sdkp" d="{d}" fill="none" stroke="{C["blue"]}" stroke-width="3" stroke-linecap="round" '
                f'stroke-dasharray="9 {L + 20:.0f}" stroke-dashoffset="{-L * .55:.0f}"/>'
                f'<rect x="172" y="{vy - 20}" width="100" height="40" rx="20" fill="#0d2240" stroke="{C["blue"]}" stroke-opacity=".7"/>'
                f'<g transform="translate(182 {vy - 12}) scale(1)"><path d="{eye_glyph}" fill="{C["blue"]}"/></g>'
                f'<text class="mono" x="212" y="{vy + 4.5}" font-size="12" font-weight="700" fill="{C["text"]}">iris SDK</text>')
    css.append(".sdkl { animation: sdkl " + loop + "; }"
               + kf("sdkl", [("0%, 30%", "stroke-opacity: .6;"), ("34%, 57%", "stroke-opacity: 1;"), ("62%, 100%", "stroke-opacity: .6;")])
               + f".sdkp {{ animation: sdkp 1.6s linear infinite; }}"
               + kf("sdkp", [("0%", "stroke-dashoffset: 9;"), ("100%", f"stroke-dashoffset: {-L:.0f};")]))

    # ---- right: the build goes out to real devices ---------------------------------------
    devices = [(722, 54, 112, 74, 7), (866, 100, 46, 86, 7), (740, 200, 86, 44, 6)]   # tablet, phone, landscape phone
    right = []
    for i, (dx, dy, dw, dh, r) in enumerate(devices):
        cx_, cy = dx + dw / 2, dy + dh / 2
        d, L = bezier((px + pw + 4, vy), (px + pw + 80, vy), (dx - 70, cy), (dx - 6, cy))
        s = 62 + i * 4
        e = s + 7
        defs.append(f'<clipPath id="dev{i}"><rect x="{dx + 3}" y="{dy + 3}" width="{dw - 6}" height="{dh - 6}" rx="{r - 2}"/></clipPath>')
        right.append(f'<path d="{d}" fill="none" stroke="{C["border"]}" stroke-width="1.5"/>'
                     f'<path class="out{i}" d="{d}" fill="none" stroke="{C["green"]}" stroke-width="3" stroke-linecap="round" '
                     f'stroke-dasharray="10 {L + 20:.0f}" stroke-dashoffset="10"/>'
                     f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="{r}" fill="url(#metal)"/>'
                     f'<rect x="{dx + 3}" y="{dy + 3}" width="{dw - 6}" height="{dh - 6}" rx="{r - 2}" fill="{C["bg1"]}"/>'
                     f'<g clip-path="url(#dev{i})">'
                     f'<rect class="lit{i}" x="{dx + 3}" y="{dy + 3}" width="{dw - 6}" height="{dh - 6}" fill="{C["green"]}" fill-opacity=".12"/>'
                     f'<rect x="{dx + 8}" y="{dy + 7}" width="{min(dw - 16, 34)}" height="3" rx="1.5" fill="{C["muted"]}" fill-opacity=".5"/>'
                     f'<g opacity=".35">{eye_outline(cx_, cy + 2, 8, C["muted"], 1.5)}</g>'
                     f'<rect class="tscan{i}" x="{dx + 3}" y="{dy + 3}" width="{dw - 6}" height="2" fill="{C["green"]}" opacity="0"/></g>'
                     f'<g class="ok{i}"><circle cx="{cx_}" cy="{cy + 2}" r="11" fill="#12261a" stroke="{C["green"]}" stroke-width="1.5"/>'
                     f'{check(cx_ - 6.6, cy - 4, C["green"], 1.2)}</g>')
        css.append(f".out{i} {{ animation: out{i} {T}s linear {D}s infinite; }}"
                   + kf(f"out{i}", [(f"0%, {s}%", "stroke-dashoffset: 10;"), (f"{e}%, 100%", f"stroke-dashoffset: {-L:.0f};")])
                   + f".tscan{i} {{ animation: tscan{i} {T}s linear {D}s infinite; }}"
                   + kf(f"tscan{i}", [(f"0%, {e}%", "opacity: 0; transform: translateY(0);"), (f"{e + .5}%", "opacity: .9; transform: translateY(0);"),
                                      (f"{e + 6}%", f"opacity: .9; transform: translateY({dh - 8}px);"),
                                      (f"{e + 6.5}%, 100%", f"opacity: 0; transform: translateY({dh - 8}px);")])
                   + f".ok{i} {{ animation: ok{i} {loop}; transform-box: fill-box; transform-origin: center; }}"
                   + kf(f"ok{i}", [(f"0%, {e + 6}%", "opacity: 0; transform: scale(.4);"), (f"{e + 8}%", "opacity: 1; transform: scale(1.2);"),
                                   (f"{e + 10}%, 94%", "opacity: 1; transform: scale(1);"), ("98%, 100%", "opacity: 0; transform: scale(1);")])
                   + f".lit{i} {{ animation: lit{i} {loop}; }}"
                   + kf(f"lit{i}", [(f"0%, {e + 6}%", "fill-opacity: 0;"), (f"{e + 9}%, 94%", "fill-opacity: .12;"), ("98%, 100%", "fill-opacity: 0;")]))

    # ---- background: the banner's tile grid with a slow light wave, and capture rings --------
    defs.append(f'<pattern id="tilev" width="18" height="18" patternUnits="userSpaceOnUse">'
                f'<rect x="3" y="3" width="12" height="12" rx="3" fill="{C["raised"]}"/></pattern>'
                f'<pattern id="tilem" width="18" height="18" patternUnits="userSpaceOnUse">'
                f'<rect x="3" y="3" width="12" height="12" rx="3" fill="#fff"/></pattern>'
                f'<mask id="tiles"><rect x="0" y="40" width="{W}" height="{H - 43}" fill="url(#tilem)"/></mask>'
                f'<linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C["blue"]}" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="{C["blue"]}" stop-opacity=".22"/><stop offset="1" stop-color="{C["blue"]}" stop-opacity="0"/></linearGradient>')
    waves = "".join(f'<circle class="wave" style="animation-name: wave{k}" cx="{mid}" cy="{vy}" r="{vr}" fill="none" '
                    f'stroke="{C["blue"]}" stroke-width="1.5" opacity="0"/>' for k in range(3))
    under = (f'<rect x="0" y="40" width="{W}" height="{H - 43}" fill="url(#tilev)" opacity=".35"/>'
             f'<g mask="url(#tiles)"><rect class="band" x="-260" y="40" width="260" height="{H - 43}" fill="url(#band)" '
             f'transform="skewX(-20)"/></g>{waves}')
    css.append(".band { animation: band 9s linear infinite; }"
               + kf("band", [("0%", "transform: skewX(-20deg) translateX(0);"), ("100%", f"transform: skewX(-20deg) translateX({W + 420}px);")])
               + f".wave {{ animation: none {T}s ease-out {D}s infinite; transform-box: fill-box; transform-origin: center; }}")
    for k in range(3):
        s = 33 + k * 7
        css.append(kf(f"wave{k}", [(f"0%, {s}%", "opacity: 0; transform: scale(1);"), (f"{s + 1}%", "opacity: .5; transform: scale(1);"),
                                   (f"{s + 16}%, 100%", "opacity: 0; transform: scale(6.5);")]))

    css.append(f"""
    .scr {{ animation: none {loop}; }}
    {kf('sA', [('0%, 28%', 'opacity: 1; transform: translateX(0);'), ('32%', 'opacity: 0; transform: translateX(-24px);'),
               ('33%, 96%', 'opacity: 0; transform: translateX(24px);'), ('100%', 'opacity: 1; transform: translateX(0);')])}
    {kf('sB', [('0%, 28%', 'opacity: 0; transform: translateX(24px);'), ('32%, 58%', 'opacity: 1; transform: translateX(0);'),
               ('62%', 'opacity: 0; transform: translateX(-24px);'), ('63%, 100%', 'opacity: 0; transform: translateX(24px);')])}
    {kf('sC', [('0%, 58%', 'opacity: 0; transform: translateX(24px);'), ('62%, 96%', 'opacity: 1; transform: translateX(0);'),
               ('100%', 'opacity: 0; transform: translateX(-24px);')])}
    .tap {{ animation: tap {loop}; transform-box: fill-box; transform-origin: center; }}
    {kf('tap', [('0%, 20%', 'opacity: 0; transform: scale(.2);'), ('21%', 'opacity: .35; transform: scale(.2);'),
                ('27%, 100%', 'opacity: 0; transform: scale(3.2);')])}
    .cap {{ animation: cap {loop}; }}
    {kf('cap', [('0%, 34%', f'stroke-dashoffset: {ring_c:.1f};'), ('56%, 100%', 'stroke-dashoffset: 0;')])}
    .seg1, .seg2 {{ transform-box: fill-box; transform-origin: left center; }}
    .seg1 {{ animation: seg1 {loop}; }}
    {kf('seg1', [('0%, 30%', 'transform: scaleX(0);'), ('34%, 96%', 'transform: scaleX(1);'), ('100%', 'transform: scaleX(0);')])}
    .seg2 {{ animation: seg2 {loop}; }}
    {kf('seg2', [('0%, 59%', 'transform: scaleX(0);'), ('63%, 96%', 'transform: scaleX(1);'), ('100%', 'transform: scaleX(0);')])}
""")
    body = (f"  {chrome(W, 'android-app — iris SDK integration')}\n  " + "".join(left) + "\n  " + "".join(right)
            + phone + "\n  " + "".join(chips))
    return panel(W, H, body,
                 label="Internship: Java, Android Studio, Git and the iris SDK feed an Android app; on the phone it goes "
                       "from Scan iris, to capturing, to Verified while its SDK calls light up; then the build reaches "
                       "three devices, each tested and checked",
                 css="\n    ".join(css) + "\n", defs="".join(defs), under=under,
                 glows=((C["blue"], .26, .5, .5), (C["green"], .14, .95, 1)))


# --------------------------------------------------------------- timeline ---

def timeline() -> str:
    W, H, y = 1000, 246, 136
    nodes = [("2022", C["purple"], "Started B.Eng. IT", "Univ. of Transport HCMC"),
             ("Dec 2025", C["blue"], "Mobile Dev Intern", "IriTech, Inc. · Android"),
             ("May 2026", C["coffee"], "Coffee POS", "ASP.NET Core MVC"),
             ("Sep 2026", C["spring"], "ENG-LMS", "Spring Boot + React"),
             ("2026", C["violet"], "B.Eng. complete", "GPA 3.33 / 4.0"),
             ("Now", C["green"], "Open to work", "Backend · Full-stack")]
    x0, x1, period = 60, 940, 9.0
    xs = [110 + i * 156 for i in range(len(nodes))]
    parts = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="url(#lineg)" stroke-width="3" stroke-linecap="round" opacity=".6"/>']
    for i, ((date, col, title, sub), x) in enumerate(zip(nodes, xs)):
        last = i == len(nodes) - 1
        delay = period * (x - x0) / (x1 - x0)
        parts.append(f'<text class="mono" x="{x}" y="{y - 26}" font-size="12.5" font-weight="{700 if last else 400}" '
                     f'fill="{col if last else C["muted"]}" text-anchor="middle">{date}</text>')
        if last:
            parts += [f'<circle class="radar" style="animation-delay:{-k * 1.1}s" cx="{x}" cy="{y}" r="9" fill="none" '
                      f'stroke="{col}" stroke-width="2"/>' for k in range(2)]
        else:
            parts.append(f'<circle class="halo" style="animation-delay:{delay:.2f}s" cx="{x}" cy="{y}" r="9" fill="none" '
                         f'stroke="{col}" stroke-width="2" opacity="0"/>')
        parts.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{C["bg0"]}" stroke="{col}" stroke-width="3"/>'
                     f'<circle cx="{x}" cy="{y}" r="3.5" fill="{col}"/>'
                     f'<text class="sans" x="{x}" y="{y + 38}" font-size="15" font-weight="700" fill="{C["text"]}" text-anchor="middle">{escape(title)}</text>'
                     f'<text class="sans" x="{x}" y="{y + 58}" font-size="11.5" fill="{C["muted"]}" text-anchor="middle">{escape(sub)}</text>')
    parts.append(f'<g class="travel"><circle cx="{x0}" cy="{y}" r="11" fill="{C["green"]}" opacity=".22"/>'
                 f'<circle cx="{x0}" cy="{y}" r="4.5" fill="#fff"/></g>')
    css = f"""
    .travel {{ animation: travel {period}s linear infinite; }}
    @keyframes travel {{ 0% {{ transform: translateX(0); opacity: 0; }} 3% {{ opacity: 1; }} 97% {{ opacity: 1; }}
                        100% {{ transform: translateX({x1 - x0}px); opacity: 0; }} }}
    .halo {{ animation: halo {period}s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes halo {{ 0% {{ transform: scale(1); opacity: .9; }} 14% {{ transform: scale(2.8); opacity: 0; }} 100% {{ opacity: 0; }} }}
    .radar {{ animation: radar 2.2s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes radar {{ 0% {{ transform: scale(1); opacity: .9; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
"""
    body = f"  {prompt(34, 46, 'git log --reverse --oneline journey')}\n  " + "\n  ".join(parts)
    label = "Journey: " + "; ".join(f"{d}: {t} ({s})" for d, _, t, s in nodes)
    defs = (f'<linearGradient id="lineg" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
            f'<stop offset="0" stop-color="{C["purple"]}"/><stop offset="1" stop-color="{C["green"]}"/></linearGradient>')
    return panel(W, H, body, label=label, css=css, defs=defs)


# --------------------------------------------------------------- workflow ---

def workflow() -> str:
    W, H = 1000, 272
    steps = [("tasklist-24", C["purple"], "Plan", ["Split each feature", "into small tasks"]),
             ("copilot-24", C["blue"], "Delegate", ["Claude Code & Codex", "draft each task"]),
             ("eye-24", C["orange"], "Review", ["I read every diff,", "line by line"]),
             ("beaker-24", C["pink"], "Test", ["CI on every PR, plus", "real-device checks"]),
             ("rocket-24", C["green"], "Ship", ["Conventional Commits,", "PR, then merge"])]
    bw, bh, gap, by = 160, 132, 31, 74
    x0 = (W - (len(steps) * bw + (len(steps) - 1) * gap)) // 2
    period = 2.0 * len(steps)
    parts = []
    for i, (oct_name, col, title, lines) in enumerate(steps):
        x = x0 + i * (bw + gap)
        parts.append(f'<rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{C["card"]}" stroke="{C["border"]}"/>'
                     f'<rect class="on" style="animation-delay:{i * 2}s" x="{x}" y="{by}" width="{bw}" height="{bh}" rx="12" '
                     f'fill="{col}" fill-opacity=".07" stroke="{col}" stroke-width="1.5" opacity="0"/>'
                     f'<text class="mono" x="{x + bw - 16}" y="{by + 26}" font-size="11" fill="{C["dim"]}" text-anchor="end">0{i + 1}</text>'
                     f'<path transform="translate({x + 16} {by + 14})" d="{all_paths(fetch(OCTICONS.format(oct_name)))}" fill="{col}"/>'
                     f'<text class="sans" x="{x + 16}" y="{by + 70}" font-size="15" font-weight="700" fill="{C["text"]}">{title}</text>')
        for k, line in enumerate(lines):
            parts.append(f'<text class="sans" x="{x + 16}" y="{by + 92 + k * 16}" font-size="11" fill="{C["muted"]}">{escape(line)}</text>')
        if i < len(steps) - 1:
            ax, ay = x + bw + 4, by + bh / 2
            parts.append(f'<line x1="{ax}" y1="{ay}" x2="{ax + gap - 10}" y2="{ay}" stroke="{C["border"]}" stroke-width="2"/>'
                         f'<path d="M{ax + gap - 12} {ay - 4} l5 4 -5 4" fill="none" stroke="{C["muted"]}" stroke-width="1.6"/>'
                         f'<circle class="pkt" style="animation-delay:{-i * .3}s" cx="{ax}" cy="{ay}" r="3" fill="{C["green"]}"/>')
    lx, rx = x0 + bw / 2, x0 + 4 * (bw + gap) + bw / 2
    ly = by + bh
    parts.append(f'<path class="loop" d="M{rx} {ly + 4} C{rx} {ly + 34} {rx - 60} {ly + 38} {W / 2} {ly + 38} '
                 f'S{lx} {ly + 34} {lx} {ly + 6}" fill="none" stroke="{C["dim"]}" stroke-width="1.6" stroke-dasharray="5 6"/>'
                 f'<path d="M{lx - 4} {ly + 11} l4 -5 4 5" fill="none" stroke="{C["dim"]}" stroke-width="1.6"/>'
                 f'<rect x="{W / 2 - 34}" y="{ly + 28}" width="68" height="20" rx="10" fill="{C["bg0"]}" stroke="{C["border"]}"/>'
                 f'<text class="mono" x="{W / 2}" y="{ly + 42}" font-size="10.5" fill="{C["soft"]}" text-anchor="middle">iterate</text>')
    css = f"""
    .on {{ animation: on {period}s ease-in-out infinite; }}
    @keyframes on {{ 0% {{ opacity: 0; }} 5%, 17% {{ opacity: 1; }} 24%, 100% {{ opacity: 0; }} }}
    .pkt {{ animation: pkt 1.5s linear infinite; }}
    @keyframes pkt {{ 0% {{ transform: translateX(0); opacity: 0; }} 15%, 80% {{ opacity: 1; }} 100% {{ transform: translateX({gap - 14}px); opacity: 0; }} }}
    .loop {{ animation: march 1.2s linear infinite; }}
    @keyframes march {{ to {{ stroke-dashoffset: -22; }} }}
"""
    body = (f'  {prompt(34, 46, "how-i-work --with-ai-agents")}\n'
            f'  <text class="sans" x="{W - 34}" y="46" font-size="13" fill="{C["dim"]}" text-anchor="end">'
            f'AI-assisted, human-reviewed</text>\n  ' + "\n  ".join(parts))
    label = "How I work: " + " → ".join(f"{t} ({' '.join(l)})" for _, _, t, l in steps) + ", then iterate."
    return panel(W, H, body, label=label, css=css)


# ----------------------------------------------------------------- footer ---

def footer() -> str:
    W, H = 1000, 190

    def wave(amp: float, base: float) -> str:
        d = f"M0 {base}"
        for _ in range(8):
            d += f" q62.5 {-amp} 125 0 t125 0"
        return d + f" L2000 {H} L0 {H} Z"

    waves = "".join(
        f'<path class="wv" style="animation-duration:{dur}s" d="{wave(amp, base)}" fill="{col}" fill-opacity="{op}"/>'
        for amp, base, col, op, dur in ((14, 140, C["violet"], .22, 16), (10, 152, C["green"], .16, 11), (8, 164, C["dotnet"], .28, 20)))
    css = """
    .wv { animation: wv 16s linear infinite; }
    @keyframes wv { to { transform: translateX(-1000px); } }
"""
    body = f"""  <text class="sans" x="{W / 2}" y="76" font-size="30" font-weight="700" fill="#f0f6fc" text-anchor="middle">Thanks for stopping by!</text>
  <text class="mono" x="{W / 2}" y="110" font-size="15" text-anchor="middle"><tspan fill="{C['green']}">$</tspan><tspan fill="{C['soft']}"> echo "let's build something together" </tspan><tspan class="blink" fill="{C['green']}">█</tspan></text>"""
    return panel(W, H, body, label="Thanks for stopping by! Let's build something together.", css=css, under=waves)


def main() -> None:
    write("banner.svg", banner())
    write("tech-stack.svg", tech_stack())
    write("experience-iritech.svg", hero_experience())
    write("project-coffee-pos.svg", hero_coffee())
    write("project-eng-lms.svg", hero_lms())
    write("project-messaging.svg", hero_chat())
    write("project-smart-parking.svg", hero_parking())
    write("timeline.svg", timeline())
    write("workflow.svg", workflow())
    write("footer.svg", footer())


if __name__ == "__main__":
    main()
