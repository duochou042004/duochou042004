#!/usr/bin/env python3
"""Generate the GitHub stats and top-languages cards for the profile README.

Self-hosted replacement for the shared github-readme-stats instance, which is
often rate-limited. Uses only the Python standard library and the GitHub
GraphQL API, and writes two animated cards in the same dark-panel style as
the illustrations in assets/ (see build_assets.py):

    <out>/stats.svg, <out>/languages.svg

Usage:  GITHUB_TOKEN=... python3 scripts/generate_cards.py <login> <out-dir>
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

# Languages that describe notebooks or generated markup rather than code written.
EXCLUDED_LANGUAGES = {"Jupyter Notebook"}
TOP_LANGUAGES = 8

# Everything is read from public repository data, which any token can see. This
# matters in Actions: the repo-scoped GITHUB_TOKEN cannot see a user's pull
# requests and the search API ignores its author: qualifier, and the profile's
# contribution calendar is not used either.
USER_QUERY = """
query($login: String!) { user(login: $login) { id } }
"""

REPOS_QUERY = """
query($login: String!, $uid: ID!, $cursor: String) {
  user(login: $login) {
    repositories(first: 50, after: $cursor, ownerAffiliations: OWNER,
                 isFork: false, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        stargazerCount
        pullRequests { totalCount }
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        defaultBranchRef {
          target { ... on Commit { history(author: {id: $uid}) { totalCount } } }
        }
      }
    }
  }
}
"""

PRS_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(first: 100, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes { merged author { login } }
    }
  }
}
"""

THEME = {
    "bg0": "#0d1117", "bg1": "#161b22", "border": "#30363d", "title": "#f0f6fc",
    "text": "#c9d1d9", "muted": "#8b949e", "track": "#21262d",
}
ACCENT_A, ACCENT_B = "#8957e5", "#3fb950"
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
WIDTH, HEIGHT = 440, 210

# Octicons (MIT), 16x16.
ICONS = {
    "merge": "M5.45 5.154A4.25 4.25 0 0 0 9.25 7.5h1.378a2.251 2.251 0 1 1 0 1.5H9.25A5.734 5.734 0 0 1 5 7.123v3.505a2.25 2.25 0 1 1-1.5 0V5.372a2.25 2.25 0 1 1 1.95-.218ZM4.25 13.5a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm8.5-4.5a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5ZM5 3.25a.75.75 0 1 0 0 .001Z",
    "commit": "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z",
    "pr": "M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354ZM3.75 2.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm0 9.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm8.25.75a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Z",
    "repo": "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z",
    "star": "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z",
}

def graphql(token: str, query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]


def count_prs(token: str, owner: str, repo: str, login: str) -> tuple[int, int]:
    """(opened, merged) pull requests authored by `login` in owner/repo."""
    opened = merged = 0
    cursor = None
    while True:
        conn = graphql(token, PRS_QUERY, {"owner": owner, "name": repo, "cursor": cursor})
        conn = conn["repository"]["pullRequests"]
        for pr in conn["nodes"]:
            if (pr["author"] or {}).get("login", "").lower() == login.lower():
                opened += 1
                merged += pr["merged"]
        if not conn["pageInfo"]["hasNextPage"]:
            return opened, merged
        cursor = conn["pageInfo"]["endCursor"]


def fetch(login: str, token: str) -> dict:
    uid = graphql(token, USER_QUERY, {"login": login})["user"]["id"]
    repos, cursor, total = [], None, 0
    while True:
        conn = graphql(token, REPOS_QUERY, {"login": login, "uid": uid, "cursor": cursor})
        conn = conn["user"]["repositories"]
        repos += conn["nodes"]
        total = conn["totalCount"]
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    langs: dict[str, dict] = {}
    commits = prs = merged = 0
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in EXCLUDED_LANGUAGES:
                continue
            entry = langs.setdefault(name, {"size": 0, "color": edge["node"]["color"] or "#8b949e"})
            entry["size"] += edge["size"]
        branch = repo["defaultBranchRef"]
        if branch:
            commits += branch["target"]["history"]["totalCount"]
        if repo["pullRequests"]["totalCount"]:
            o, m = count_prs(token, login, repo["name"], login)
            prs, merged = prs + o, merged + m

    return {
        "commits": commits,
        "prs": prs,
        "merged": merged,
        "repos": total,
        "stars": sum(r["stargazerCount"] for r in repos),
        "languages": sorted(langs.items(), key=lambda kv: kv[1]["size"], reverse=True),
    }


def frame(theme: dict, title: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{theme['bg0']}"/><stop offset="1" stop-color="{theme['bg1']}"/></linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{ACCENT_A}"/><stop offset="1" stop-color="{ACCENT_B}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.05" cy="0" r="0.7"><stop offset="0" stop-color="#512BD4" stop-opacity=".38"/><stop offset="1" stop-color="#512BD4" stop-opacity="0"/></radialGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="frame"><rect width="{WIDTH}" height="{HEIGHT}" rx="16"/></clipPath>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    .ic {{ animation: ic 3s ease-in-out infinite; }}
    @keyframes ic {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .4; }} }}
    .shine {{ animation: shine 4.5s ease-in-out infinite; }}
    @keyframes shine {{ 0% {{ transform: translateX(0); }} 60%, 100% {{ transform: translateX({WIDTH + 120}px); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg)"/><rect width="{WIDTH}" height="{HEIGHT}" fill="url(#glow)"/>
    <rect x="0" y="{HEIGHT - 3}" width="{WIDTH}" height="3" fill="url(#accent)"/>
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="16" fill="none" stroke="{theme['border']}"/>
  <text x="24" y="40" font-size="17" font-weight="700" fill="{theme['title']}">{escape(title)}</text>
  <rect x="24" y="50" width="44" height="3" rx="1.5" fill="url(#accent)"/>
{body}
</svg>
"""


def stats_card(data: dict, theme: dict) -> str:
    rows = [
        ("commit", "Commits", data["commits"]),
        ("pr", "Pull requests", data["prs"]),
        ("merge", "Pull requests merged", data["merged"]),
        ("repo", "Public repositories", data["repos"]),
    ]
    if data["stars"]:
        rows.append(("star", "Stars earned", data["stars"]))
    step = 30 if len(rows) <= 4 else 24
    parts = []
    for i, (icon, label, value) in enumerate(rows):
        y = 88 + i * step
        parts.append(
            '  <g>'
            f'<path class="ic" style="animation-delay:{-i * 0.6:.1f}s" transform="translate(24 {y - 12})" d="{ICONS[icon]}" fill="{ACCENT_A if i % 2 == 0 else ACCENT_B}"/>'
            f'<text x="50" y="{y}" font-size="14" fill="{theme["text"]}">{escape(label)}</text>'
            f'<text x="{WIDTH - 24}" y="{y}" font-size="14" font-weight="600" text-anchor="end" fill="{theme["title"]}">{value:,}</text></g>'
        )
    return frame(theme, "GitHub activity", "\n".join(parts))


def languages_card(data: dict, theme: dict) -> str:
    langs = data["languages"]
    total = sum(v["size"] for _, v in langs) or 1
    top = langs[:TOP_LANGUAGES]
    parts = []

    # Stacked bar.
    bar_x, bar_y, bar_w = 24, 74, WIDTH - 48
    parts.append(f'  <clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5"/></clipPath>')
    parts.append(f'  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5" fill="{theme["track"]}"/>')
    x = float(bar_x)
    segs = []
    for name, v in top:
        w = bar_w * v["size"] / total
        segs.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{w + 0.5:.2f}" height="10" fill="{v["color"]}"/>')
        x += w
    segs.append(f'<rect class="shine" x="{bar_x - 120}" y="{bar_y}" width="90" height="10" fill="url(#shine)" opacity=".5"/>')
    parts.append(f'  <g clip-path="url(#bar)">{"".join(segs)}</g>')

    # Two-column legend.
    for i, (name, v) in enumerate(top):
        col, row = i % 2, i // 2
        lx = 24 + col * ((WIDTH - 48) // 2)
        ly = 114 + row * 24
        pct = 100 * v["size"] / total
        parts.append(
            '  <g>'
            f'<circle class="ic" style="animation-delay:{-i * 0.4:.1f}s" cx="{lx + 5}" cy="{ly - 4.5}" r="5" fill="{v["color"]}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-size="13" fill="{theme["text"]}">{escape(name)}'
            f' <tspan fill="{theme["muted"]}">{pct:.1f}%</tspan></text></g>'
        )
    return frame(theme, "Most used languages", "\n".join(parts))


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    login, out = sys.argv[1], Path(sys.argv[2])
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set")
    data = fetch(login, token)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stats.svg").write_text(stats_card(data, THEME), encoding="utf-8")
    (out / "languages.svg").write_text(languages_card(data, THEME), encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k != "languages"}))
    print("top languages:", [n for n, _ in data["languages"][:TOP_LANGUAGES]])


if __name__ == "__main__":
    main()
