<div align="center">

# 🏓 PCB Ping-Pong Medal

**A wearable circuit board that lights up, and dares you to reflash it.**

[![License: MIT](https://img.shields.io/badge/license-MIT-0f7d33.svg)](LICENSE)
&nbsp;![MCU: ATtiny1616](https://img.shields.io/badge/MCU-ATtiny1616-8a1f1f.svg)
&nbsp;![Firmware: megaTinyCore](https://img.shields.io/badge/firmware-megaTinyCore-8a1f1f.svg?logo=arduino&logoColor=white)
&nbsp;![EDA: KiCad](https://img.shields.io/badge/EDA-KiCad-0f7d33.svg?logo=kicad&logoColor=white)
&nbsp;![Cost: ~6 EUR/medal](https://img.shields.io/badge/cost-~6_EUR_per_medal-555.svg)

<img src="docs/screenshots/IMG_20260611_113117184.jpg" alt="Four finished medals on KdG lanyards with their LED rings lit" width="760">

**[Reflash it](#reflash-your-medal) · [How it works](#how-it-works) · [Make your own](#make-your-own) · [Build journey](docs/build-plan.md)**

▶ Watch: [all four running](docs/screenshots/VID_20260611_113119922.mp4) · [animation demo](docs/screenshots/VID_20260609_153741362.mp4) · [first bring-up](docs/screenshots/VID_20260609_152656122.mp4)

</div>

---

A round 45 mm ENIG PCB on a lanyard, built for the KdG Graduaat IoT ping-pong
tournament. The board *is* the medal: an ATtiny1616 plays an 8-LED ring
animation when you flip the switch, a CR2032 lives on the back, and reflashing
the chip with your own animation is part of the prize.

| Front (gold ENIG, LED comet) | Back (CR2032, switch, rank box) |
|:---:|:---:|
| ![Four medal fronts on lanyards](docs/screenshots/IMG_20260611_113055291.jpg) | ![Medal backs with coin cell and marked rank](docs/screenshots/IMG_20260611_113102251.jpg) |

The hardware was designed **code-first**: the schematic and netlist generated
from Python with circuit-synth, the board placed, routed, and silkscreened
headlessly through the KiCad `pcbnew` API plus Freerouting, and the animation
core developed test-first on the host. The [build journey](docs/build-plan.md)
walks through it; the [design notes](docs/design.md) cover the rationale.

## How it works

![Schematic overview: ATtiny1616 with an 8-LED ring, CR2032 plus slide switch, and UPDI programming pads](hardware/cs/medal-sch.png)

An ATtiny1616 sits at the center and direct-drives 8 LEDs in a ring, each
through its own 470 Ω resistor (`PAx → R → LED → GND`). A CR2032 powers it
through a slide switch; two capacitors decouple the rail. Three back pads
(J1: GND / VCC / UPDI) let you reflash it. That is the whole circuit, generated
and verified net-for-net against the netlist
([`hardware/cs/medal-sch.pdf`](hardware/cs/medal-sch.pdf)).

## Reflash your medal

Reprogramming the medal is the point: it is a wearable dev board. The three pads
at the bottom of the back are the programming header **J1** (back view, lanyard
hole up): **GND · VCC · UPDI**.

> **Take the CR2032 out while flashing.** The programmer powers the board.

### What you need

Either of:

- **An Arduino Uno** (or Nano), a 4.7 kΩ resistor, and 3 jumper wires. One time,
  upload the vendored jtag2updi sketch to the Uno. Then wire D6 through the
  4.7 kΩ resistor to UPDI, 5V to VCC, and GND to GND. Step-by-step with the
  breadboard jig: [`BUILD_GUIDE.md`](hardware/cs/medalv2/BUILD_GUIDE.md).
- **A 3.3 V USB-serial adapter** (CP2102 / CH340 / FT232, at 3.3 V, not 5 V).
  Wire TX through the 4.7 kΩ resistor to UPDI, RX to UPDI, 3V3 to VCC, GND to GND.

<div align="center">
<img src="hardware/cs/medalv2/wiring_jig.png" alt="Wiring diagram: Arduino Uno through a breadboard with a 4.7 kilohm resistor on UPDI to the medal's J1 pads" width="680">
</div>

### Flash

On Windows, `flash.ps1` compiles and uploads in one go:

```powershell
firmware\flash.ps1 -Port COM7 -BurnFuses -Test   # fresh chip: set fuses + run the LED self-test
firmware\flash.ps1 -Port COM7 -Rank 1            # medal firmware; rank = victory pulses (1-4)
firmware\flash.ps1 -Port COM7 -Programmer serialupdi -Rank 2   # USB-serial adapter instead of the Uno
```

On other platforms, call `arduino-cli` directly with `--programmer jtag2updi`
(or `serialupdi`). The commands are in [`firmware/README.md`](firmware/README.md).

### Make it yours

The firmware is split so the fun part is easy and safe to hack:

- **`firmware/medal/config.h`** holds the knobs: `RANK` (victory pulses on
  power-up), `SHOW_MS` (how long the show plays before the chip deep-sleeps),
  and `BLINK_TEST` (wiring self-test mode).
- **`firmware/medal/animations.cpp`** holds the animations. An animation is just
  a function that fills 8 brightness bytes (0 to 255, one per LED) for a given
  time `t_ms`. Edit `spin_frame` / `pulse_frame`, or add your own frame function
  and call it from `medal.ino`. No Arduino knowledge needed here: it is pure C++
  you can unit-test on your laptop.

  ```sh
  sh firmware/test/run-tests.sh
  ```

Reflash, flip the switch, admire. Keep only a few LEDs bright at once: the
CR2032 sags if you light all 8 at full brightness, and the battery lasts much
longer with comet or chase patterns. The medal animates for about 12 seconds
after you slide the switch ON, then the MCU drops to power-down sleep (µA range).
Cycle the switch to replay.

## Make your own

1. **Order the boards** from the gerbers and assembly files in
   [`hardware/cs/medalv2/fab/`](hardware/cs/medalv2/fab/). JLCPCB assembles the
   top-side SMD parts; the battery holder, switch, and header are hand-soldered
   (parts list in [`bom/bom.csv`](bom/bom.csv)). This is what you are ordering:

   | Front render | Back render |
   |:---:|:---:|
   | ![Board render, front](hardware/cs/medalv2/medalv2-top.png) | ![Board render, back](hardware/cs/medalv2/medalv2-bottom.png) |

2. **Assemble and flash.** Follow [`FINISHING.md`](hardware/cs/medalv2/FINISHING.md),
   or [`BUILD_GUIDE.md`](hardware/cs/medalv2/BUILD_GUIDE.md) for the
   Arduino-Uno-as-programmer jig.

   | Hand-soldering the holders | Flashing via the Uno jig |
   |:---:|:---:|
   | ![Assembly bench with boards, holders, and a soldering iron](docs/screenshots/IMG_20260609_150844819.jpg) | ![Medal in helping hands, wired to an Arduino Uno breadboard jig](docs/screenshots/IMG_20260609_152459662.jpg) |

3. **Hang it on a ribbon** and lose gracefully at ping pong.

Per-medal cost lands around 5 to 7 EUR including the share of the PCB run.

## Repository layout

| Path | What's inside |
|---|---|
| [`firmware/medal/`](firmware/medal/) | megaTinyCore sketch and the pure-C++ animation core |
| [`firmware/test/`](firmware/test/) | host unit tests for the animation core (no hardware needed) |
| [`firmware/flash.ps1`](firmware/flash.ps1) | compile and flash a medal (jtag2updi or SerialUPDI) |
| [`firmware/jtag2updi/`](firmware/jtag2updi/) | vendored [jtag2updi](https://github.com/ElTangas/jtag2updi) (MIT): turns an Arduino Uno into a UPDI programmer |
| [`hardware/cs/`](hardware/cs/) | code-defined hardware: circuit-synth schematic, pcbnew layout and routing scripts, final board in `medalv2/` |
| [`hardware/cs/medalv2/fab/`](hardware/cs/medalv2/fab/) | gerbers, drill, JLCPCB assembly BOM and CPL |
| [`hardware/art/`](hardware/art/) | medal-face silkscreen SVG |
| [`bom/`](bom/) | parts list with LCSC numbers and per-medal cost |
| [`docs/`](docs/) | design and build documentation |

## License

MIT, see [LICENSE](LICENSE). The vendored `firmware/jtag2updi/` is MIT by
[Joao N. Rosa](https://github.com/ElTangas/jtag2updi).
