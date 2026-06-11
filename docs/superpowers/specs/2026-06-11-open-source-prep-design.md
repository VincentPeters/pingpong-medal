# Open-source prep — design

Date: 2026-06-11
Goal: make this repo a clean public open source repository on GitHub.

## Decisions (approved)

- **License:** MIT for everything (hardware, firmware, scripts), © 2026 Vincent Peters.
  `firmware/jtag2updi/` stays vendored: it is MIT-licensed upstream (Joao N. Rosa),
  keeps its own LICENSE file, and is credited in the README.
- **Content:** curate to the final design. Delete `_v1`–`_v5`/`_fun*`/`_textdev`
  board iterations, one-off inspect/silk experiment scripts, and intermediate or
  variant render PNGs. Keep the final medalv2 board, fab outputs, build docs,
  final renders, wiring jig, and the scripts the reproducible pipeline uses.
- **Docs:** convert the internal planning docs into plain design docs —
  `docs/superpowers/specs/...` → `docs/design.md`,
  `docs/superpowers/plans/...` → `docs/build-plan.md` — stripped of AI-workflow
  framing. Review `docs/pla.md` and merge or drop it. Write a new public-facing
  README (what it is, render, layout, build/flash instructions, ordering, license,
  credits).
- **History:** keep git history as-is (5 clean commits). Secrets sweep over tracked
  files and history before pushing.
- **Publish:** commit pending final-design work first, then the cleanup; create a
  public GitHub repo with `gh` and push after user review.

## Steps

1. Commit pending real work (final board, firmware, BOM, fab outputs, build docs,
   useful scripts) as a "final design" commit.
2. Delete iteration cruft; extend `.gitignore` (`.impeccable/`, `_*.kicad_*`
   patterns, generated zips).
3. Add root MIT LICENSE.
4. Restructure docs + write public README.
5. Secrets sweep (tracked files + history).
6. Commit prep changes; create public GitHub repo; user reviews; push.
