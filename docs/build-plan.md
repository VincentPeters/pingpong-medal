# How this was built

The project was built in phases, each verified before the next. This doc is the
map; the per-area READMEs hold the detail.

## 1. Firmware first (host-testable, no hardware)

The animation core is pure C++17 with no Arduino dependencies, developed
test-first on the host:

```sh
sh firmware/test/run-tests.sh   # clang++ builds + runs firmware/test/test_main.cpp
```

`spin_frame` (comet with fading tail, ≤3 LEDs lit at once) and `pulse_frame`
(triangle-wave victory pulse) are specified by the unit tests. The on-target
sketch (`medal.ino`) only renders frames with software PWM and sleeps.

## 2. Code-defined schematic

The schematic and netlist were generated **from Python** with
[circuit-synth](https://github.com/circuit-synth/circuit-synth) — no GUI. The
entire circuit lives in `hardware/cs/medal.py`; the netlist was verified
node-by-node against the design and the firmware pin-map contract
(`docs/design.md`). See `hardware/cs/README.md` for how to regenerate it.

## 3. Code-driven layout + headless autoroute

The board (`hardware/cs/medalv2/`) was placed and routed without the KiCad GUI,
using the `pcbnew` Python API and headless Freerouting: `layout.py` builds the
placed board from the netlist (LED ring, round outline, lanyard hole),
`route_v2.py` routes it in place and fills the GND pours. Result: 112 tracks,
2 vias, 0 unconnected nets. The hard-won KiCad-headless gotchas are documented
in `hardware/cs/README.md`.

The final silkscreen (arc text, boss ring, ON/OFF labels, back rank box) was
likewise scripted onto the board and is baked into `medalv2.kicad_pcb`.

## 4. Verification

- `kicad-cli pcb drc` — 0 errors on the final board.
- `hardware/cs/verify_circuit.py` — dumps pad→net for every component to
  confirm full circuit connectivity against the pin map.
- Firmware self-test (`flash.ps1 -Test`) marches D1→D8 on real hardware,
  proving MCU, LEDs, polarity, and solder joints in one shot.

## 5. Fab + assembly (JLCPCB, hybrid)

`kicad-cli` exports gerbers + drill to `hardware/cs/medalv2/fab/`.
`hardware/cs/gen_jlcpcb_assembly.py` generates the JLCPCB assembly BOM + CPL
from the pos export and `bom/bom.csv` LCSC numbers. Assembly is hybrid: JLCPCB
places the top-side SMD set (MCU, LEDs, resistors, caps); the battery holder,
slide switch, and J1 header are hand-soldered.

## 6. Finishing

When boards arrive: `hardware/cs/medalv2/FINISHING.md` (per-board runbook) and
`hardware/cs/medalv2/BUILD_GUIDE.md` (the Arduino-Uno-as-UPDI-programmer jig,
step by step). Flash each medal with `firmware/flash.ps1 -Port <COM> -Rank N`.
