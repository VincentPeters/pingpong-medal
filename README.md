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

## How it works

![Schematic overview: ATtiny1616 with an 8-LED ring, CR2032 + slide switch, and UPDI programming pads](hardware/cs/medal-sch.png)

An ATtiny1616 sits at the center and direct-drives 8 LEDs in a ring, each through
its own 470 Ω resistor (`PAx → R → LED → GND`). A CR2032 powers it through a
slide switch; two caps decouple the rail. Three back pads (J1: GND/VCC/UPDI) let
you reflash it. That's the whole circuit — generated and verified net-for-net
against the netlist ([`hardware/cs/medal-sch.pdf`](hardware/cs/medal-sch.pdf)).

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

**Flash a medal:** see [Reflash your medal](#reflash-your-medal) below.

## Reflash your medal

Reprogramming the medal is the point — it's a wearable dev board. The three
pads at the bottom of the back are the programming header **J1** (back view,
lanyard hole up): **GND · VCC · UPDI**.

**Take the CR2032 out while flashing** — the programmer powers the board.

### What you need

Either of:

- **An Arduino Uno** (or Nano) + a 4.7 kΩ resistor + 3 jumper wires. One-time:
  upload the vendored jtag2updi sketch to the Uno, then wire
  `D6 —[4.7 kΩ]— UPDI`, `5V — VCC`, `GND — GND`. Full step-by-step with the
  breadboard jig: [`hardware/cs/medalv2/BUILD_GUIDE.md`](hardware/cs/medalv2/BUILD_GUIDE.md).
- **A 3.3 V USB-serial adapter** (CP2102/CH340/FT232 — 3.3 V, not 5 V):
  `TX —[4.7 kΩ]— UPDI`, `RX — UPDI`, `3V3 — VCC`, `GND — GND`.

The Uno jig, wired up:

![wiring diagram: Arduino Uno through a breadboard with a 4.7 kΩ resistor on UPDI to the medal's J1 pads](hardware/cs/medalv2/wiring_jig.png)

### Flash

On Windows, `flash.ps1` does compile + upload in one go:

```powershell
firmware\flash.ps1 -Port COM7 -BurnFuses -Test   # first flash on a fresh chip: set fuses + LED self-test
firmware\flash.ps1 -Port COM7 -Rank 1            # the medal firmware; rank = victory pulses (1-4)
firmware\flash.ps1 -Port COM7 -Programmer serialupdi -Rank 2   # USB-serial adapter instead of Uno
```

On other platforms, use `arduino-cli` directly with
`--programmer jtag2updi` (or `serialupdi`) — commands in
[`firmware/README.md`](firmware/README.md).

### Make it yours

The firmware is split so the fun part is easy and safe to hack:

- **`firmware/medal/config.h`** — the knobs: `RANK` (victory pulses on
  power-up), `SHOW_MS` (how long the show plays before the chip deep-sleeps),
  `BLINK_TEST` (wiring self-test mode).
- **`firmware/medal/animations.cpp`** — the animations. An animation is just a
  function that fills 8 brightness bytes (0–255, one per LED) for a given time
  `t_ms`. Edit `spin_frame` / `pulse_frame` or add your own frame function and
  call it from `medal.ino`. No Arduino knowledge needed for this part — it's
  pure C++ you can unit-test on your laptop:

  ```sh
  sh firmware/test/run-tests.sh
  ```

- Reflash, flip the switch, admire. Tip: keep only a few LEDs bright at any
  instant — the CR2032 sags if you light all 8 at full brightness, and the
  battery lasts much longer with comet/chase patterns.

The medal plays its animation for ~12 s after you slide the switch ON, then the
MCU goes to power-down sleep (µA). Cycle the switch to replay.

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
