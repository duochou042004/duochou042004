# Design system

The owner's favourite part of the profile is the motion: the animated banner
started it, and every illustration now follows the same look. The goal is
"WOW, but professional": lively, never noisy or gimmicky.

## Look

- **Panel.** Each illustration is a dark rounded panel built by `panel()`:
  - a diagonal gradient from `#0d1117` to `#161b22`;
  - two soft radial glows (default .NET purple top-left, Spring green bottom-right);
  - a 1px `#30363d` border with `rx="16"`;
  - a 3px purple→green accent bar along the bottom.
- **Palette.** The `C` dict in `build_assets.py` holds GitHub's dark-theme colours plus:
  - brand accents: `dotnet #512BD4`, `spring #6DB33F`, `coffee #c69c6d`;
  - status colours: `green #3fb950` = done/live/ok, `blue #58a6ff` = in progress,
    `orange #f0883e` = waiting, `red #f85149` = recording or alert only.
- **Type.** System fonts only (`SANS` and `MONO` stacks). Web fonts never load inside `<img>`.
  - Headings: sans, 700 weight.
  - Code, terminal and data text: mono.
- **Motifs.** The terminal prompt `duong@github:~$ <command>` (`prompt()`), the
  macOS-style window bar (`chrome()`) and the blinking `█` cursor.
- **Sizes:**
  - full-width panels are **1000 px wide** (banner 260 tall, experience 300,
    timeline 246, workflow 272, footer 190, tech stack 548);
  - project illustrations are **480 × 250** (`HERO_W`, `HERO_H`), shown two
    per row in a table.
  - Text smaller than ~10 px becomes unreadable once the 480 px heroes are scaled
    down to a column, so keep it at 10 px or above.
- **Icons:**
  - skillicons.dev (MIT);
  - Simple Icons `simple-icons@16.36.0` (CC0);
  - Primer Octicons `@primer/octicons@19.42.0` (MIT).

  Icons are fetched at build time and inlined. Keep the versions pinned, and
  only bump to a release that is at least two weeks old.

## Animation rules

1. **The first frame is complete.** Static renderers show the SVG's base
   attributes: GitHub Mobile, link previews, and users with reduced motion. So:
   - anything that moves must *start* in a sensible visible state;
   - to start mid-cycle, use **negative `animation-delay`**. Never use a fade-in
     from `opacity: 0`;
   - rotating layers (the banner taglines) give only the *first* layer base
     `opacity="1"`;
   - `check_assets.py` fails on `<text opacity="0">`, and on any group of text
     layers where none is visible.
   - A purely decorative effect with no text (the experience card's capture
     rings, tap ripple and test scans) may start at `opacity="0"`, as long as
     the static frame reads as complete without it.
   - **Story loops** (`hero_experience()` is the model): give every moving part
     the same duration and the same negative delay, make the base attributes
     the end state ("Verified", every call lit, every device checked), and pick
     the delay so the loop starts inside that end state's hold. Static
     renderers and the first animated frame then show the same scene, and the
     parts stay in sync. Ambient loops (link pulses, the tile wave) can run on
     their own shorter cycles.
   - **Swapping text layers** (the phone's three screens): give every `<g>` the
     same `class` (the checker groups layers by the exact class string) and
     pick each one's keyframes with an inline `style="animation-name: …"`. Let
     the fades overlap, or there is a moment with no layer visible. Screen
     changes use Material's shared-axis transition: fade plus a ~24 px slide,
     easing `cubic-bezier(.2, 0, 0, 1)`.
   - **Show the owner's own work** (D10). An illustration of a job shows what
     the owner did there, not the employer's core technology.
2. **`@media (prefers-reduced-motion: reduce)` turns everything off.** It is in
   `BASE_CSS`, so every `panel()` gets it automatically.
3. **Pure CSS keyframes inside the SVG.** No SMIL, no script, no external CSS.
   GitHub serves the SVG through `<img>`, where scripts never run.
4. **Calm timing.**
   - Ambient loops run at 2–4 s (pulses, floats, blinking).
   - Story loops run at 6–16 s (a ticket crossing the kitchen display, the gate
     arm, the timeline particle).
   - Only a few things move at once, and the movements are small (a few px float).
5. **Each animation tells the project's story.** The animation should show what
   the thing *does*: an order moving through the kitchen, a plate being read and
   the gate lifting, read receipts turning blue. Avoid generic sparkle.
6. **Accessibility.**
   - Every SVG has `role="img"`, an `aria-label` and a `<title>` (all from `panel(label=…)`).
   - Every README `<img>` has `alt` text that describes the content, not just "image".

## README conventions

- `##` sections, each with one emoji. The order is:
  intro → tech stack → experience → featured projects → journey → how I
  work → stats → footer.
- English, with British spelling ("licence", "programme"). Plain and concrete:
  say what the thing does, avoid hype words. "Xin chào" in the intro is the one
  Vietnamese touch, and it is intentional.
- Experience uses a one-column `<table>` with two rows: the full-width
  illustration on top, then the role, dates, bullets and badges. It stays
  readable on a phone, unlike a side-by-side split.
- Featured projects use a 2×2 `<table>`. Each cell contains:
  - the illustration (linked to the repo);
  - an `###` title link;
  - a one-paragraph description;
  - 4–5 bullets;
  - shields.io `flat-square` badges for the stack.
- Blank lines around Markdown inside `<td>` are required, or GitHub won't render
  the Markdown in them.
