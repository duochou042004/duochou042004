# Backlog

Priorities: **P1** next up, **P2** soon, **P3** when convenient. Each item says
where its work happens and when it counts as done. Before starting an item,
read [AGENTS.md](../AGENTS.md). After finishing one, move it to "Done" at the
bottom with the date and commit.

---

## B2 (P2): Replace old-username CI badges in two other repos

**Why.** The `coffee-pos` and `cuoiky` READMEs still link their CI badges to
`github.com/tduo1404pty1802/...`. GitHub redirects them today, but the old
name is free to be registered, and then the badges break.

**Where:** other repositories. **Ask the owner before pushing there.**

**Done when:** both READMEs use `duochou042004`, and both badges render on
their repo pages. As of 2026-12-03, no other public repo's README uses the old name.

## B3 (P2): Keep the daily stats job alive

**Why.** GitHub can disable scheduled workflows in public repos after 60 days
without repository activity. It is unclear whether the job's own pushes to
`output` count as activity.

**Where:** GitHub Actions.

**Done when:**
- Around **2027-02-01**, `gh run list --workflow profile-cards.yml` still shows
  daily runs.
- If it doesn't: re-enable the workflow (`gh workflow enable profile-cards.yml`),
  and add a documented keep-alive approach, agreed with the owner.

## B4 (P3, owner's call): Profile sidebar

The GitHub sidebar shows the display name "duoch04", with no bio and no
location. Suggested:
- name "Chau Thai Duong";
- bio "Fresher developer · .NET · Java · Full-stack";
- location "Ho Chi Minh City, Vietnam".

The owner said **"not now"** on 2026-12-03. Don't raise it again unless the
owner does.

## Ideas (not committed to; discuss with the owner first)

- Pin the four featured repos on the profile (account setting, so ask).
- A light-theme variant of the panels using `<picture>` + `prefers-color-scheme`.
  The dark panels already look fine on the light theme, so this is low value.
- When ENG-LMS ships, change its badge from `in development` and add a live demo link.

---

## Done

- 2026-12-03: Profile README, banner and stats cards (`549c4fd` … `01909b6`).
- 2026-12-03: Animated illustrations everywhere; featured projects swapped (`e0ec593`).
- 2026-12-03: "More projects" removed; handover docs, `check_assets.py`,
  `snapshot.sh` and the Checks CI added (the commit that added this file).
- 2026-12-03: B1, the Experience section with an animated iris-capture
  illustration; Journey shows only the timeline (`250a69b`). Checks run
  `47142454644` green; live profile: 39 images, 0 broken, readable at 375 px
  (the illustration itself is small there; see GOTCHAS.md).
- 2026-12-03: B1 redesign after owner review (D10): full-width 1000 × 300
  scene of the owner's own work above the text (`77e2932`). Checks run
  `47153028423` green; live: 39 images, 0 broken, the 1000 × 300 asset
  served, no sideways scroll at 375 px (image about 265 px wide there).
