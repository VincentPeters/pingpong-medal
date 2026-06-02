# Code-defined hardware (circuit-synth)

Experiment: generate the medal's KiCad schematic + netlist **from Python**, with no
GUI, using [circuit-synth](https://github.com/circuit-synth/circuit-synth). This is
the "AI can drive the hardware phases" proof-of-concept.

## Source
- `medal.py` — the entire circuit defined in code: ATtiny1616, 8 LED+resistor pairs
  (MCU wired by SOIC-20 pin number per the firmware pin-map contract), CR2032 +
  slide switch, decoupling/bulk caps, UPDI header.

## How to run
circuit-synth lives in the project venv. KiCad 10 is a per-user install, so put its
`bin` on PATH (for `kicad-cli`) and run Python in UTF-8 mode (circuit-synth prints
emoji):

```powershell
$env:PYTHONUTF8=1
$env:Path += ";C:\Users\me\AppData\Local\Programs\KiCad\10.0\bin"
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
$cli="C:\Users\me\AppData\Local\Programs\KiCad\10.0\bin\kicad-cli.exe"
& $cli sch erc  --output erc.rpt          medal\kdg_pingpong_medal.kicad_sch
& $cli sch export pdf --output medal-sch.pdf medal\kdg_pingpong_medal.kicad_sch
```
