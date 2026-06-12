# Code-defined hardware (circuit-synth)

Experiment: generate the medal's KiCad schematic + netlist **from Python**, with no
GUI, using [circuit-synth](https://github.com/circuit-synth/circuit-synth). This is
the "AI can drive the hardware phases" proof-of-concept.

## Source
- `medal.py` — the entire circuit defined in code: ATtiny1616, 8 LED+resistor pairs
  (MCU wired by SOIC-20 pin number per the firmware pin-map contract), CR2032 +
  slide switch, decoupling/bulk caps, UPDI header.

## How to run
circuit-synth lives in a project venv (`pip install circuit-synth`). Put KiCad's
`bin` on PATH (for `kicad-cli`) and run Python in UTF-8 mode (circuit-synth prints
emoji):

```powershell
$env:PYTHONUTF8=1
$env:Path += ";<KiCad install>\bin"   # e.g. C:\Program Files\KiCad\10.0\bin
Push-Location hardware\cs
& "..\..\.venv\Scripts\python.exe" medal.py
Pop-Location
```

This generates `medal/` (`.kicad_pro`, `.kicad_sch`, `.net`, `.json`).

## Result (2026-06-02, circuit-synth 0.12.1, KiCad 10.0.3)
- ✅ Generated a real KiCad project from code; symbols/footprints resolved from the
  KiCad 10 libraries.
- ✅ **Netlist connectivity is exactly correct** — verified node-by-node against the
  design spec and the firmware pin-map (`kdg_pingpong_medal.net`).
- ⚠️ The auto-generated schematic uses label-based connectivity with *hierarchical*
  labels in a single (flat) root sheet, so `kicad-cli sch erc` reports 65
  violations. These are **label-type and placement artifacts, not wiring errors**
  (the netlist is correct). A cleanup pass is needed before the drawn schematic is
  ERC-clean: emit as a hierarchical sheet or convert to global labels, add
  no-connect flags on the unused MCU GPIO (PB1–PB5, PC0–PC3) and SW1 pin 3.
- ⚠️ No `.kicad_pcb` emitted; PCB layout + routing is a separate step (e.g.
  Freerouting headless), and the EG1218 slide-switch footprint isn't in this KiCad's
  stock library (pick/curate a real footprint before layout).

## Verify
```powershell
kicad-cli sch erc --output erc.rpt medal\kdg_pingpong_medal.kicad_sch
```

## Readable overview schematic (`medal-sch.pdf`)

The auto-drawn KiCad sheet is label-based and scattered (see the ERC note above).
For documentation, `draw_schematic.py` redraws the **same circuit** with real
wires + standard VCC/GND power flags — ATtiny1616, the 8 resistor+LED chains,
CR2032/slide-switch power, decoupling, and the UPDI pads. It is verified
net-for-net against `medal/kdg_pingpong_medal.net`. Outputs `medal-sch.pdf`,
`.svg`, and `.png` (embedded in [`docs/design.md`](../../docs/design.md)).

```powershell
.\..\..\.venv\Scripts\python.exe draw_schematic.py   # needs: pip install schemdraw
```

## PCB: code-driven layout + headless autoroute (medalv2/)

The board was taken to a fully-routed 2-layer PCB **without the KiCad GUI**, using
the KiCad `pcbnew` Python API + Freerouting. `medalv2/` is the working board (the
user hand-edited some placement in KiCad; that placement is the source of truth).

Scripts (run with KiCad's bundled python — has `pcbnew`):
- `layout.py` — builds the initial placed board from the netlist (8-LED ring, MCU,
  CR2032 holder/switch/UPDI, round 45 mm Edge.Cuts + 4 mm lanyard hole). Nets
  assigned from the `.net`. **Regenerates placement — do not run against a
  hand-edited board.**
- `nudge.py` — moves specific parts (C1/C2 clear of U1, SW1 in from the edge, J1
  clear of the holder). Footprint moves only.
- `route_v2.py` — operates on `medalv2/` IN PLACE, preserving placement: strips old
  tracks/zones, exports Specctra DSN, runs **Freerouting** headless (needs Java 25 +
  `.tools/freerouting-2.2.4.jar`), imports the SES, and fills GND pours on both
  layers. `BuildConnectivity()` before the fill is required or the filler orphans
  the imported tracks.

Hard-won gotchas (KiCad 10 headless `pcbnew`):
- `ZONE_FILLER` segfaults on a `CreateEmptyBoard()` in-memory board; fill on a
  loaded board, after Edge.Cuts exist, and call `board.BuildConnectivity()` first.
- Use `board.RemoveNative(item)` (not `Remove`) to delete tracks/zones — `Remove`
  hits a `thisown` SWIG-ownership bug.
- `ImportSpecctraSES` re-creates GND zones; strip zones again after import so you
  end with exactly your two pours (else duplicate-zone DRC cascade).
- KiCad exports a *filled* zone to DSN as thousands of copper wires → Freerouting
  chokes. Route the pour-LESS board, then pour afterward.

### Result (medalv2): fully routed
- 112 tracks, 2 vias, GND pour on F.Cu + B.Cu, **0 unconnected nets**.
- Remaining DRC: ~12 cosmetic silkscreen overlaps (auto-placed refdes) + 1
  back-side courtyard advisory (J1 pin near the large CR2032 holder — a placement
  trade-off on a cramped 45 mm back; nudge in GUI if desired).
- Renders: `medalv2-top.png`, `medalv2-bottom.png`.

### Remaining to fab
Tidy silkscreen, then `kicad-cli pcb export gerbers/drill`, merge the silkscreen art
with **gerbolyze**, and run the **JLCDFM** pre-order check.
