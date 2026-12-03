#!/usr/bin/env python3
"""Check that the profile README and its SVG illustrations meet the house rules.

Runs offline with the standard library only, locally and in CI
(.github/workflows/checks.yml). Each rule below exists because breaking it
was either a real bug in this repo or would silently degrade the profile;
see docs/DESIGN.md and docs/GOTCHAS.md for the reasoning.

Usage:  python3 scripts/check_assets.py
Exit status is 1 if any rule fails, with one line per problem.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
SVG_NS = "{http://www.w3.org/2000/svg}"

MAX_KIB = 160               # tech-stack.svg, the largest, is ~95 KiB
RADIUS = 'rx="16"'          # every panel uses the same rounded frame
REQUIRED_CSS = "prefers-reduced-motion"
# Personal data that must never be published on the profile.
FORBIDDEN_TEXT = [re.compile(r"(?:\+?84|\b0)\s?\d{2,3}[\s.]?\d{3}[\s.]?\d{3,4}\b")]  # VN phone numbers


def check_svg(path: Path) -> list[str]:
    problems: list[str] = []
    name = f"assets/{path.name}"
    text = path.read_text(encoding="utf-8")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return [f"{name}: not well-formed XML ({exc})"]

    if root.tag != f"{SVG_NS}svg":
        problems.append(f"{name}: root element is not <svg>")
    if root.get("role") != "img" or not root.get("aria-label"):
        problems.append(f'{name}: root <svg> needs role="img" and a non-empty aria-label')
    if root.find(f"{SVG_NS}title") is None:
        problems.append(f"{name}: missing a <title> for screen readers")
    if not (root.get("width") and root.get("height") and root.get("viewBox")):
        problems.append(f"{name}: root <svg> needs width, height and viewBox")

    # GitHub serves README images through camo inside <img>, where external
    # resources and scripts never load. Anything external would just be blank.
    for el in root.iter():
        for attr, value in el.attrib.items():
            if attr.endswith("href") and not value.startswith("#"):
                problems.append(f"{name}: external reference {value[:60]!r}")
        if el.tag in (f"{SVG_NS}script", f"{SVG_NS}foreignObject", f"{SVG_NS}image"):
            problems.append(f"{name}: <{el.tag.removeprefix(SVG_NS)}> is not allowed")
    if re.search(r"url\((?!#)", text) or "@import" in text or "@font-face" in text:
        problems.append(f"{name}: CSS loads an external resource (url(), @import or @font-face)")

    if "animation" in text and REQUIRED_CSS not in text:
        problems.append(f"{name}: animates but has no prefers-reduced-motion rule")
    if RADIUS not in text:
        problems.append(f"{name}: missing the shared rx=16 panel frame (build it with panel())")

    # The first frame must be complete. An element that starts fully hidden is
    # only acceptable when it is a decorative effect layer; text never is.
    for el in root.iter(f"{SVG_NS}text"):
        if el.get("opacity") == "0":
            problems.append(f"{name}: text starts at opacity 0, so static renderers show it blank")
    for el in root.iter(f"{SVG_NS}g"):
        if el.get("opacity") == "0" and el.find(f".//{SVG_NS}text") is not None:
            # Allowed only for rotating layers where another sibling is visible
            # at t=0 (the banner taglines); require a visible sibling.
            siblings = [s for s in root.iter(f"{SVG_NS}g") if s.get("class") == el.get("class")]
            if not any(s.get("opacity") != "0" for s in siblings):
                problems.append(f"{name}: every '{el.get('class')}' layer starts hidden")

    size_kib = len(text.encode()) / 1024
    if size_kib > MAX_KIB:
        problems.append(f"{name}: {size_kib:.0f} KiB is over the {MAX_KIB} KiB budget")

    visible = " ".join("".join(el.itertext()) for el in root.iter(f"{SVG_NS}text"))
    for pattern in FORBIDDEN_TEXT:
        if pattern.search(visible):  # only visible text: path data is full of digits
            problems.append(f"{name}: looks like it contains a phone number")
    return problems


def check_readme(svgs: set[str]) -> list[str]:
    problems: list[str] = []
    text = README.read_text(encoding="utf-8")

    used = set(re.findall(r'src="(assets/[^"]+)"', text))
    for ref in sorted(used):
        if not (ROOT / ref).is_file():
            problems.append(f"README.md: image {ref} does not exist")
    for orphan in sorted(svgs - used):
        problems.append(f"README.md: {orphan} is built but never shown (remove it from build_assets.py or use it)")

    for tag in re.findall(r"<img\b[^>]*>", text):
        if not re.search(r'\balt="[^"]+"', tag):
            problems.append(f"README.md: <img> without alt text: {tag[:80]}")

    for target in re.findall(r'href="(scripts/[^"]+|\.github/[^"]+|docs/[^"]+)"', text):
        if not (ROOT / target).exists():
            problems.append(f"README.md: link to missing file {target}")

    if "tduo1404pty1802" in text:
        problems.append("README.md: uses the old username tduo1404pty1802")
    for pattern in FORBIDDEN_TEXT:
        if pattern.search(text):
            problems.append("README.md: looks like it contains a phone number")
    return problems


def main() -> int:
    svgs = sorted(ASSETS.glob("*.svg"))
    problems = [p for svg in svgs for p in check_svg(svg)]
    problems += check_readme({f"assets/{s.name}" for s in svgs})
    for p in problems:
        print(f"FAIL {p}")
    print(f"{len(svgs)} SVGs and README.md checked: "
          f"{'all rules pass' if not problems else f'{len(problems)} problem(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
