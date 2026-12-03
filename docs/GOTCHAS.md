# Gotchas

Problems already hit in this repo. Each one cost a debugging round, so read
this list before touching the SVGs or the workflows.

## SVG and rendering

**Gradient on a perfectly horizontal or vertical line renders nothing.**
- A `<line>` has a zero-height bounding box.
- So a gradient with the default `gradientUnits="objectBoundingBox"` has no area to paint.
- This made the timeline's line invisible.
- **Fix:** `gradientUnits="userSpaceOnUse"`, with explicit `x1`/`x2` (see `lineg` in `timeline()`).

**Rotations and scales spin around the wrong point.**
- CSS transforms in SVG default to the canvas origin `(0, 0)`.
- For a shape that scales or rotates in place, use
  `transform-box: fill-box; transform-origin: center;` (halos, radar).
- Alternatively, give an explicit pixel origin, as the gate arm does:
  `transform-origin: 453px 210px`.

**Fade-ins blank the static frame.**
- An early version faded elements in from `opacity: 0`.
- GitHub Mobile and link previews then showed empty cards.
- **Fix:** base attributes are always the visible state; use negative
  `animation-delay` to start mid-cycle.

**A CSS `transform` replaces the element's `transform` attribute.**
- `check()` positions its path with `transform="translate(…) scale(…)"`.
- Animating `transform` on that same path (a pop) throws the attribute away,
  and the check jumps to the canvas origin.
- **Fix:** wrap it in a `<g>` and animate the group (the experience card's `.ok0`–`.ok2` checks).

**Multi-path icons need every path.** The Octicon `eye-24` has two `<path>`s.
Taking only the first showed a lone dot. Use `all_paths()` for Octicons.

**Inlined icons clash on ids.**
- Several skillicons use the same gradient ids.
- When they are inlined into one document, they overwrite each other's fills.
- `prefix_ids()` gives each icon a unique prefix (`i0-`, `i1-`, …). Always pass a fresh `uid`.

**Small glyphs on custom tiles.** Simple Icons are 24-unit glyphs. On the
256-unit tile they need `translate(48 48) scale(6.667)`, or they look tiny next
to the skillicons.

**Layout collisions only show up when you look.**
- Read receipts overlapped "Seen"; they were moved left.
- Parking slots touched the gate arm; they were moved up.
- Always run `scripts/snapshot.sh` and look at the PNGs; don't trust the coordinates.

**Headless Chrome hangs with `--virtual-time-budget`** on SVGs with infinite
animations. `snapshot.sh` uses `--force-prefers-reduced-motion` instead, which
shows exactly the static frame.

**GitHub caches images through camo.** After a push, an updated SVG can take a
minute or two to appear. Hard-refresh before assuming a bug.

## GitHub API and Actions

**The workflow's `GITHUB_TOKEN` is repo-scoped, so most "user" queries come back empty or fail:**

| Query | Result in Actions |
|---|---|
| REST `search/issues?q=author:…` | 422 error |
| REST `search/commits?q=author:…` | ignores `author:` and counts about 18 billion commits |
| GraphQL `user.pullRequests` | 0 |

What works is per-repository GraphQL data on public repos (decision D3 in DECISIONS.md).

**The contribution calendar is private.** Don't use calendar-based numbers
(decision D4).

**The very first workflow run failed.** That was the REST search above, and it
was fixed in commit `703938f`. The failure in the run history is expected.

## Repo hygiene

**`__pycache__/` was committed once by accident.** `.gitignore` now covers it.

**The Playwright MCP writes a `.playwright-mcp/` log folder into the repo
root.** `.gitignore` covers it; don't commit it.

**At phone width the two-column tables get small.** On a 375 px screen, an
illustration in a 50 % cell is about 150 px wide, so its smallest text is no
longer legible. The README text beside it stays readable. The Featured
projects grid still has this; Experience was fixed with a stacked layout
(full-width image, text below; the image is about 315 px wide on a phone).

**`stroke-dashoffset` pulses need each path's own length.** The light pulses
on curved links are a short dash (`stroke-dasharray="10 L"`) whose offset runs
from 10 to −L. A shared keyframe across paths of different lengths stops some
pulses early or late. `hero_experience()` computes each Bézier's length and
gives every link its own keyframes.

**The old username.**
- The owner renamed `tduo1404pty1802` → `duochou042004`.
- GitHub redirects old links only until someone else registers the freed name.
- So replace old-name links wherever they appear. `check_assets.py` rejects
  them in this README.
