# Backlog

Priorities: **P1** next up, **P2** soon, **P3** when convenient. Each item says
where its work happens and when it counts as done. Before starting an item,
read [AGENTS.md](../AGENTS.md). After finishing one, move it to "Done" at the
bottom with the date and commit.

---

## B1 (P1): Experience section with an animated illustration

**Why.** Decision D7 in [DECISIONS.md](DECISIONS.md). The IriTech internship is
the owner's only professional role, but today it is plain text under the
Journey timeline, and visitors miss it.

**Where:** `scripts/build_assets.py`, `README.md`.

**Spec.**

1. **New illustration.**
   - Add `hero_experience()` → `assets/experience-iritech.svg`, size `HERO_W × HERO_H` (480 × 250).
   - Window bar: `chrome(W, "android-app — iris capture")` or similar.
   - Left: an Android phone outline. On its screen, a stylised eye (an almond
     outline, the iris as concentric circles, the pupil) inside a capture frame.
   - Motion that tells the story "capture → verify":
     - focus rings closing in on the iris (`transform-box: fill-box; transform-origin: center`);
     - a scan line sweeping the eye;
     - a capture progress bar filling;
     - a status chip ending in a green "Match ✓".
   - **First-frame rule:** the static frame must already read as a successful
     capture. Show the "Match ✓" chip and a full progress bar at base
     attributes, and animate *from* those states using negative delays. See
     DESIGN.md, rule 1.
   - Right side: three or four short rows in the hero style (check marks with
     `check()`, mono labels). For example: `Java · Android SDK`,
     `iris-capture SDK integrated`, `review → revise → ship`, `tested on real devices`.
     Only claims that are already in the README or CV.
   - **No IriTech logo or brand colours, and nothing resembling the real app.**
     Keep the scene generic.
   - Glows: maybe `C["blue"]` and `C["green"]`, so the card is distinct from the
     purple-led project cards.
2. **README.**
   - Add `## 💼 Experience` **between "🧰 Tech stack" and "🚀 Featured projects"**.
   - Use a one-row, two-column `<table>`:
     - left cell (≈45%): the illustration, linked to `https://iritech.com`;
     - right cell: an `###` heading "Mobile Application Development Intern", then
       "[IriTech, Inc.](https://iritech.com) · Dec 2025 – Apr 2026 · Ho Chi Minh City";
     - then the three existing bullets, moved from Journey and kept word-for-word
       unless the owner asks otherwise;
     - then badges: Java, Android, Android Studio, Git.
   - Remember the blank lines around Markdown inside `<td>` (DESIGN.md).
   - Give the image a descriptive `alt`.
3. **Journey** keeps only the timeline image. Remove the IriTech paragraph and
   bullets from there, so the role isn't shown twice.

**Done when:**
- `python3 scripts/build_assets.py && python3 scripts/check_assets.py` pass,
  and the **Checks** workflow is green.
- The `snapshot.sh` PNG of the new SVG shows a complete, success-state scene
  with no overlaps.
- A full animation cycle was watched in a browser and nothing jumps at the
  loop point.
- On the live profile: zero broken images, the section sits in the agreed
  place, and it is readable in a phone-width window.
- The owner has seen it and is happy, or has asked for tweaks.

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
