---
name: openverse-sfx
description: Find, check the licence of, download and credit REAL recorded sound effects from the official Openverse API (api.openverse.org/v1/audio) for videos, motion design, animations and interfaces - whooshes, clicks, impacts, foley, ambience. Use whenever a video or animation needs real recordings that the local library (~/Sounds/SFX) lacks, when the user asks for free / CC0 / royalty-free sound effects, or during sound design together with earshot (listening, matching, alternatives). Keeps ~/Sounds/SFX/CREDITS.csv up to date.
---

# Openverse SFX: real recordings with licences you can prove

Openverse indexes openly licensed audio (mostly Freesound, also Wikimedia, Jamendo and others). This skill searches it,
shows real results only, downloads what the user or the project needs, files it in the shared library and records the
credit. Script: `scripts/openverse_sfx.py` (Python standard library only; run with `python`).

## Rules

- **Never invent results.** Every title, duration, author, licence and URL you show comes from the API output of this
  run. If a search returns nothing, say so and try other words.
- **Never assume a sound is free for commercial use.** The licence decides:
  | licence | commercial use | what to do |
  |---|---|---|
  | `cc0`, `pdm` | yes, no credit needed | default filter; still logged in CREDITS.csv |
  | `by` | yes, **with credit** | only with `--with-attribution`; put the credit line (CREDITS.csv `attribution`) in the video description |
  | `by-sa` | share-alike can bind the finished work | blocked unless the user explicitly accepts (`--allow-sa`) |
  | `by-nc*`, `by-nd`, `sampling+`, `nc-sampling+`, unknown | no | never download for a project |
  When the user needs commercial use (default for client and social videos), search with the default `cc0,pdm`.
- The script re-reads the licence from the API at download time and refuses incompatible ones; do not bypass it.
- Use only `https://api.openverse.org/v1/audio/`. Anonymous use is rate limited (a few hundred requests a day, result
  counts capped at 240): search with focused words instead of many broad queries.
- Do not send personal data in queries (no names, emails, project names): only words describing the sound.

## Workflow

1. **Name the sound in plain recording words.** Openverse matches titles and tags, not meanings: "whoosh", "swoosh",
   "swish", "air pass", "mouse click", "keyboard typing", "paper slide", "camera shutter", "wood knock", "glass tap",
   "impact thud", "riser", "room tone". Try 2-3 synonyms for one need.
2. **Search** (short sounds for motion: `--max-s 3`):
   ```
   python ~/.claude/skills/openverse-sfx/scripts/openverse_sfx.py search "whoosh" --max-s 3 -n 8
   ```
3. **Present the options** to the user as a short table: #, name, duration, author, licence, source, page URL. Mark
   the ones that fit the moment and why (length, attack, character from the title/tags). Claude cannot hear: say that
   choices are by metadata, and offer earshot's `describe` / `match` on the downloaded files to check them by ear-model.
4. **Download** the chosen ids into a category folder:
   ```
   python ~/.claude/skills/openverse-sfx/scripts/openverse_sfx.py download <id> [<id> ...] --category whoosh
   ```
   Files go to `~/Sounds/SFX/openverse/<category>/<title>_<id8>.<ext>`; each one gets a CREDITS.csv row (file, id,
   title, creator, licence + version + URL, source, landing page, download URL, attribution line, category, duration,
   date).
5. **Re-index Real SFX** so placement can use the new sounds:
   ```
   python ~/.claude/skills/real-sfx/scripts/build_index.py
   ```
6. **Credits in the deliverable.** For any `by` sound used in a video, add its `attribution` text to the delivery notes
   / video description. `python .../openverse_sfx.py credits` prints the whole file.

## With the other sound tools

- **real-sfx** (skill): reads the film, finds the moments, places sounds frame-accurately from `~/Sounds/SFX`, keeps
  voice and music, exports `*_sfx.mp4`, a separate SFX track and a cue report. Openverse fills the library gaps.
- **earshot** (MCP server + skill): listens for you - `describe`, `match`, `rank`, `compare`, `realness`, `critique` -
  and can `make` / `build` a sound when no recording fits. Use it to check Openverse downloads before placing them.
- Other sources the user may bring (read each licence first): Freesound directly (CC0 filter), Sonniss GDC bundles,
  Mixkit, Pixabay. This skill only downloads through Openverse.

## Check

`python ~/.claude/skills/openverse-sfx/scripts/openverse_sfx.py search "whoosh" -n 3` must print three real results with
`[OK ]` and a `cc0` or `pdm` licence.
