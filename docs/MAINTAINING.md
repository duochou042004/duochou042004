# Maintaining the profile

## Repo map

| Path | What it is | Edited by |
|---|---|---|
| `README.md` | The profile page itself | hand |
| `assets/*.svg` | Animated illustrations shown in the README | **generated**, never by hand |
| `scripts/build_assets.py` | Builds every `assets/*.svg` (stdlib only, fetches pinned icons) | hand |
| `scripts/generate_cards.py` | Builds the stats + languages cards from the GitHub GraphQL API | hand |
| `scripts/check_assets.py` | Offline checker for the house rules (SVGs + README) | hand |
| `scripts/snapshot.sh` | PNG of every SVG's static frame, via headless Chrome | hand |
| `.github/workflows/checks.yml` | CI: scripts compile, house rules, `assets/` up to date | hand |
| `.github/workflows/profile-cards.yml` | Daily job: regenerates the stats cards to the `output` branch | hand |
| `output` branch | Only `stats.svg` + `languages.svg`, force-pushed by the daily job | **generated** |
| `AGENTS.md`, `CLAUDE.md`, `docs/` | Handover and maintenance docs | hand |

The README uses **relative** paths (`assets/x.svg`) for illustrations, which
GitHub resolves on the profile page, and **absolute** raw URLs for the stats
cards, because those live on the `output` branch.

## Commands

```bash
python3 scripts/build_assets.py          # rebuild assets/ (needs network for icons)
python3 scripts/check_assets.py          # house rules; must print "all rules pass"
scripts/snapshot.sh /tmp/snap            # PNGs of each SVG's static frame
GITHUB_TOKEN="$(gh auth token)" python3 scripts/generate_cards.py duochou042004 /tmp/cards   # stats cards locally
gh workflow run profile-cards.yml        # regenerate the live stats cards now
```

Requirements: Python 3.10+ (no packages), `google-chrome` or `chromium` for
`snapshot.sh`, `gh` for the token and workflow commands.

## Common changes

| To change… | Edit | Then |
|---|---|---|
| Banner taglines | `taglines` in `banner()` | rebuild |
| Tech stack icons | `STACK` list. Kinds: `sk` (skillicons id), `si` (Simple Icons slug + colour), `db`, `txt`, `signalr` | rebuild; keep the README `alt` text in sync |
| Journey milestones | `nodes` in `timeline()`. Keep 6 (the spacing is `110 + i·156`), or recompute the spacing | rebuild; update the README `alt` text |
| How-I-work steps | `steps` in `workflow()` (icon names are Primer Octicons, `-24` size) | rebuild |
| A project card's text | `README.md` only | none |
| A project illustration | its `hero_*()` function | rebuild, snapshot, look at it |
| Stats card rows / colours | `stats_card()` / `languages_card()` / `THEME` in `generate_cards.py` | push; the workflow runs on changes to that script |

### Adding a new illustration

1. Write `def hero_x() -> str:` in `build_assets.py`. Copy the shape of an existing
   one: `chrome(W, "title")` for the window bar, the body, then a `css` string,
   and finally `return panel(W, H, body, label=..., css=..., glows=...)`.
2. Register it in `main()` with `write("name.svg", hero_x())`.
3. Reference it from `README.md` with descriptive `alt` text. `check_assets.py`
   fails on assets that are built but never shown.
4. Follow every rule in [DESIGN.md](DESIGN.md), especially "first frame complete".

## Verify a change

Do this before every push. `main` is live the moment you push.

1. `python3 scripts/build_assets.py && python3 scripts/check_assets.py`
2. `scripts/snapshot.sh /tmp/snap`, then **look at** the PNGs you touched. They
   show the static frame: nothing blank, clipped or overlapping.
3. Look at the animation itself. Watch a full cycle: the longest is 16 s
   (banner taglines).
   - Serve the files over localhost; agent browsers may refuse `file://` or
     show it as a still image:
     `python3 -m http.server 8765 --bind 127.0.0.1 --directory assets`, then open
     `http://127.0.0.1:8765/<name>.svg`.
   - Opened directly (not through `<img>`), the SVG's animations are scriptable,
     so you can freeze any moment of the loop and check the loop point:
     `document.getAnimations().forEach(a => { a.pause(); a.currentTime = 2400; })`.
     `currentTime` is in ms on the page timeline, so negative delays are
     already applied.
   - To preview the whole README as GitHub renders it, before pushing:
     `gh api markdown -f mode=gfm -f context=duochou042004/duochou042004 -F text=@README.md > body.html`,
     wrap it in a page next to a copy of `assets/`, and serve that folder the
     same way. Check a phone width (375 px) too.
4. Commit, push, then open <https://github.com/duochou042004> (or
   `https://github.com/duochou042004/duochou042004` for the same README) and:
   - count broken images: in the page's dev console, run
     `[...document.querySelectorAll('article img')].filter(i => !i.complete || !i.naturalWidth).length`,
     which should be `0`;
   - check the section anchors still work (the intro links to `#-how-i-work`);
   - check a narrow, phone-sized window: the 2-column tables shrink but must stay readable.
5. GitHub caches images through *camo*. A changed SVG can take a minute or two
   to update, so hard-refresh before deciding something is broken.
6. `gh run list --limit 3`: the **Checks** workflow must be green.

## The stats cards

`profile-cards.yml` runs:

- daily at 00:17 UTC;
- on pushes that change `generate_cards.py` or the workflow;
- on demand.

It runs `generate_cards.py` with the workflow's `GITHUB_TOKEN`, then
force-pushes a one-commit `output` branch containing only the two SVGs.
History on `output` is deliberately not kept.

The numbers come only from **public, non-fork repositories owned by the user**.
For why, see DECISIONS.md D3 and GOTCHAS.md.

- **Commits** = commits on each default branch authored by the user's id.
- **Pull requests** = PRs authored by the user in those repos (and how many were merged).
- **Languages** = bytes per language, with Jupyter Notebook excluded.

If the cards look wrong, run the script locally with your own token (see
Commands) and compare.

GitHub may disable scheduled workflows in public repos after 60 days without
repository activity. If the cards stop updating, re-enable the workflow in the
Actions tab (or run `gh workflow enable profile-cards.yml`) and run it once.
See BACKLOG.md.
