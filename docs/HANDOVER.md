# Handover: state as of 2026-12-03

You are picking up a finished, live profile. The next phase is adding to it,
not repairing it. Read this page, then [BACKLOG.md](BACKLOG.md).

## What exists and works

Live at <https://github.com/duochou042004>, from top to bottom:

| Section | Content | Source |
|---|---|---|
| Banner | Name, role, four rotating taglines, light-wave tile grid | `banner()` |
| Badges | Email, location, GitLab, "open to fresher roles" | README |
| 👋 Intro | Degree, internship, stack, current project, AI-assisted workflow | README |
| 🧰 Tech stack | Six categories of floating icons | `tech_stack()`, `STACK` |
| 💼 Experience | The IriTech internship: a full-width scene (toolchain and iris SDK → app on a phone → devices), then the role, dates, three bullets and badges below it | `hero_experience()` + README |
| 🚀 Featured projects | 2×2 cards: Coffee POS, ENG-LMS, Smart Parking (`cuoiky`), Messaging (`Social-development`), each with its own animated scene | `hero_*()` + README |
| 🧭 Journey | Six-milestone timeline with a travelling light (the timeline only, since B1) | `timeline()` |
| 🤖 How I work | Plan → Delegate → Review → Test → Ship loop | `workflow()` |
| 📊 GitHub stats | Stats and languages cards, regenerated daily | `generate_cards.py` → `output` branch |
| Footer | Waves, a thank-you line, a mailto link | `footer()` |

## Evidence

- **Live check, 2026-12-03,** done in a real browser on the profile page:
  - all images loaded, with 0 broken;
  - the animations ran: the kitchen-display ticket moved, the parking gate
    lifted, the taglines rotated;
  - all four featured cards linked to the right repos.
- **B1 live check, 2026-12-03** (commit `250a69b`): 39 images, 0 broken; the
  Experience section sits between Tech stack and Featured projects; the
  `#-how-i-work` anchor still resolves; no horizontal scroll at 375 px.
- **Experience redesign live check, 2026-12-03** (commit `77e2932`, D10):
  39 images, 0 broken; the new 1000 × 300 asset is served; no sideways scroll
  at 375 px.
- **Workflow runs** (`gh run list --workflow profile-cards.yml`):
  - success since commit `703938f`;
  - the latest at handover is run `47098834863` (success);
  - the first run failed for a known, fixed reason (GOTCHAS.md).
- **Last card numbers:** 1341 commits, 330 PRs (317 merged), 11 public repos.
  Use them as a sanity range. They only grow.
- **Static frames:** `scripts/snapshot.sh` renders every SVG at handover with a
  complete first frame. Re-run it to compare.
- **Rules:** `python3 scripts/check_assets.py` prints `all rules pass`, and a
  rebuild is byte-identical (D9 in DECISIONS.md).

## What the owner cares about

These are the owner's own reactions and requests, in order of strength:

1. **Motion with a "WOW" factor.** They loved the animated banner and asked
   for the same feel everywhere. New sections should be animated illustrations
   in the same style, not plain text or third-party widgets.
2. **Their core identity is .NET / Java full-stack.** The featured projects
   were chosen to show it (D5). Minor projects stay off the page (D6).
3. **Being asked before structural changes.** They like to hear options with a
   clear recommendation, then decide. For the IriTech section, they asked for
   ideas, and the agreed result is D7.
4. **Quality over speed.** They asked for this handover specifically to avoid
   errors and a drop in quality between phases.

## How to start

```bash
git clone https://github.com/duochou042004/duochou042004 && cd duochou042004
python3 scripts/build_assets.py && python3 scripts/check_assets.py   # expect: all rules pass, no git diff
scripts/snapshot.sh /tmp/snap                                         # look at the PNGs
```

Then pick the next item in [BACKLOG.md](BACKLOG.md) (B1 is done). To learn the patterns, read
`hero_parking()` in `build_assets.py`, the closest existing example of a
"device + detection + success" scene.

## Open questions for the owner

- None open for the backlog's next items, except as noted below.
- B2 needs an OK to push to `coffee-pos` and `cuoiky`.
- B4 is parked until the owner brings it up.
