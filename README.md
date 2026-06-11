# PCB Ping-Pong Medal

A wearable PCB medal for the KdG Graduaat IoT ping-pong tournament. The board
*is* the medal: a round 45 mm ENIG PCB on a lanyard, an ATtiny1616 that plays an
8-LED ring animation on power-up, a CR2032 on the back — and reflashing the chip
with your own animation is part of the prize.

![The four finished medals on KdG lanyards, LED ring animation running](docs/screenshots/IMG_20260611_113117184.jpg)

▶ Watch: [all four medals running](docs/screenshots/VID_20260611_113119922.mp4) ·
[full animation demo](docs/screenshots/VID_20260609_153741362.mp4) ·
[first board bring-up](docs/screenshots/VID_20260609_152656122.mp4)

| Front (gold ENIG, LED comet) | Back (CR2032, switch, rank box) |
|---|---|
| ![four medal fronts on lanyards](docs/screenshots/IMG_20260611_113055291.jpg) | ![medal backs with coin cell and marked rank](docs/screenshots/IMG_20260611_113102251.jpg) |

The hardware was designed **code-first**: the schematic/netlist generated from
Python with circuit-synth, the board placed, routed, and silkscreened headlessly
via the KiCad `pcbnew` API + Freerouting, and the animation core developed
test-first on the host. See [docs/build-plan.md](docs/build-plan.md) for the
journey and [docs/design.md](docs/design.md) for the design rationale.

## Layout

- `firmware/medal/` — megaTinyCore sketch + pure-C++ animation core
- `firmware/test/` — host unit tests for the animation core (no hardware needed)
- `firmware/flash.ps1` — compile + flash a medal (jtag2updi or SerialUPDI)
- `firmware/jtag2updi/` — vendored [jtag2updi](https://github.com/ElTangas/jtag2updi) (MIT) to turn an Arduino Uno into a UPDI programmer
- `hardware/cs/` — the code-defined hardware: circuit-synth schematic, pcbnew layout/routing scripts, and the final board in `medalv2/`
- `hardware/cs/medalv2/fab/` — gerbers, drill, JLCPCB assembly BOM + CPL
- `hardware/art/` — medal-face silkscreen SVG
- `bom/` — parts list with LCSC numbers and per-medal cost
- `docs/` — design + build docs

## Quick start

**Run the firmware tests (no hardware):**

```sh
sh firmware/test/run-tests.sh
```

**Build the firmware** (needs [arduino-cli](https://arduino.github.io/arduino-cli/) + [megaTinyCore](https://github.com/SpenceKonde/megaTinyCore)):

```sh
arduino-cli compile --fqbn megaTinyCore:megaavr:atxy6:chip=1616,clock=10internal firmware/medal
```

**Flash a medal** (Windows; see `firmware/README.md` for the wiring):

```powershell
firmware\flash.ps1 -Port COM7 -BurnFuses -Test   # first flash on a fresh chip + LED self-test
firmware\flash.ps1 -Port COM7 -Rank 1            # the real firmware; rank = victory pulses
```

## Make your own

1. Order boards from the gerbers + assembly files in `hardware/cs/medalv2/fab/`
   (JLCPCB assembles the top-side SMD; battery holder, switch, and header are
   hand-soldered — parts list in `bom/bom.csv`). The board renders:

   | Front | Back |
   |---|---|
   | ![board render, front](hardware/cs/medalv2/medalv2-top.png) | ![board render, back](hardware/cs/medalv2/medalv2-bottom.png) |

2. When they arrive, follow `hardware/cs/medalv2/FINISHING.md`, or
   `hardware/cs/medalv2/BUILD_GUIDE.md` for the Arduino-Uno-as-programmer jig:

   | Hand-soldering the holders | Flashing via the Uno jig |
   |---|---|
   | ![assembly bench: boards, holders, soldering iron](docs/screenshots/IMG_20260609_150844819.jpg) | ![medal in helping hands, wired to an Arduino Uno breadboard jig](docs/screenshots/IMG_20260609_152459662.jpg) |

3. Hang it on a ribbon and lose gracefully at ping pong.

Per-medal cost is roughly €5–7 including the PCB-assembly share.

## License

MIT — see [LICENSE](LICENSE). The vendored `firmware/jtag2updi/` is MIT by
[Joao N. Rosa](https://github.com/ElTangas/jtag2updi).
