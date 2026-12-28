# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the harness prompt's standing answers for one-shot runs (2026-12-27).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-27 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-27 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-27 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-27 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first; abbreviate only as a flagged last resort |
| D5 | 2026-12-27 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version |
| D6 | 2026-12-27 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking |
| D7 | 2026-12-27 | Existing saves, memory cards, savestates | user supplies, none | None provided: build the debug tool |
| D8 | 2026-12-27 | Review agent | claude, codex, opencode, antigravity | codex (`review_agent.py`, `vqa.py`) |
| D9 | 2026-12-27 | Publishing | - | (replaced by D10) Commit and push to main. Never `gh release create`, never change repo visibility: the run ends at a built, verified release zip |
| D10 | 2026-12-28 | Publish v1.0, and repo visibility | public, stay private | Publish v1.0 with lowercase name entry and make the repo public, once the release gates pass |
