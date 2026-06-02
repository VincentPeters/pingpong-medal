# KdG IoT Ping Pong Medal — Design Spec

**Date:** 2026-06-02
**Status:** Approved for planning

## Overview

A PCB-as-medal for the KdG Graduaat IoT ping pong tournament. The board *is* the
medal: a round PCB hangs from a lanyard, an ATtiny1616 drives an 8-LED ring
animation on power-up, and students reflash the chip as a hands-on exercise.
Quantity: 4 medals, all identical boards, differentiated by rank after fab.

## Locked decisions

| Area | Decision |
|---|---|
| Quantity | 4 medals, identical boards |
| Form | Round PCB, ~45 mm diameter, ENIG finish (gold copper faces) |
| Lanyard | 4 mm hole near top edge, keepout ring (no copper/traces) around it |
| Power | CR2032 coin cell + holder, slide switch in series with VCC |
| MCU | ATtiny1616 (20-pin SOIC), runs directly off the coin cell |
| LEDs | 8 plain single-color LEDs in a ring, direct GPIO drive, one series resistor each |
| LED color | Warm white / amber (complements gold ENIG face) |
| Trigger | Power-up only: play animation, then deep sleep; flip switch to replay |
| Flashing | UPDI via serial-UPDI adapter; megaTinyCore toolchain |
| Rank | Applied after fab (see Rank differentiation) |

## Hardware architecture

Single round PCB, ~45 mm diameter, ENIG finish. 4 mm lanyard hole near the top
with a dashed keepout ring — no copper, traces, or components inside the ring so
the jump ring/lanyard cannot short or chafe anything.

**Blocks:**

- **MCU — ATtiny1616 (20-pin SOIC).** Runs directly off the coin cell; its
  1.8–5.5 V operating range covers a fresh-to-flat CR2032. UPDI pin (PA0) reserved
  for programming — not used for an LED.
- **Power.** CR2032 holder on the back, slide switch in series with VCC so the
  off position is true zero drain. Decoupling: 0.1 µF at the MCU VCC/GND, plus a
  ~4.7–10 µF bulk cap to support LED current peaks from the coin cell.
- **LEDs.** 8 plain single-color LEDs arranged in a ring near the rim. Each LED is
  **direct-driven from its own GPIO** through an individual series resistor sized
  for ~2–4 mA (visible but gentle on the cell). Direct drive (not charlieplexing)
  keeps the firmware beginner-friendly and lets students PWM each LED
  independently. The 1616 has ample GPIO for 8 LEDs + UPDI.
- **Programming interface.** Three exposed pads — **UPDI / VCC / GND** — as a small
  unpopulated 1×3 header footprint (or pogo-pad targets) for student reflashing.

**Current budget.** CR2032 (~220 mAh) comfortably sources a few mA sustained.
Animations should keep only a small number of LEDs lit at any instant (chasing /
spinning patterns) to keep average current low; the play-then-sleep behavior means
quiescent draw is dominated by power-down sleep (~µA).

## Firmware architecture

- **Toolchain.** megaTinyCore (Arduino) flashed over **SerialUPDI** — the
  lowest-friction path for students. PlatformIO is an acceptable alternative but
  megaTinyCore/Arduino is the documented default.
- **Behavior.** On power-up (switch on): play the animation once (or for a short
  fixed window), then enter **deep sleep** (LEDs off, MCU power-down). To replay,
  flip the switch off then on. This satisfies the "low average current, sleep
  between animations" constraint.
- **Structure.** A small software-PWM/animation layer over the 8 LED pins with a
  clean `pin map → frame → render` loop, so students only edit the animation
  function. Ships with:
  - Two example animations (e.g. ring spin, victory pulse).
  - A **`blink-test`** build that lights each LED in sequence to verify the board
    and the pin map.
  - Rank-specific startup patterns (see below).

## Rank differentiation (identical boards)

All 4 boards share one set of gerbers. Rank is applied after fabrication, layered:

1. **Lanyard/ribbon color** per rank (e.g. gold / silver / bronze / blue) —
   primary differentiator, zero board cost.
2. **Firmware-encoded rank.** Since LEDs are single-color, rank shows as a distinct
   startup pattern (e.g. N victory spins, or a number blink). Flashing the correct
   build per medal is part of the student exercise.
3. **Optional silkscreen rank box** on the back to mark 1–4 with a marker or a
   printed label.

## Repository structure & deliverables

```
hardware/        KiCad project (schematic, board)
hardware/art/    medal-face silkscreen SVG (paddle, ball, "KdG IoT Ping Pong", rank box)
firmware/        megaTinyCore source + build/flash README
bom/             parts list with LCSC/supplier numbers + per-medal cost
fab/             gerbers + drill, exported via kicad-cli
README.md        overview + build order
.gitignore       .superpowers/, build artifacts, KiCad backups
```

The repo is not yet under git — `git init` as part of setup.

## Toolchain

- **KiCad** (8/9): `kicad-cli` for ERC/DRC and gerber + drill export. `pcbnew`
  Python API only if scripted board edits prove necessary (otherwise YAGNI).
- **Firmware:** megaTinyCore via Arduino CLI (or PlatformIO), SerialUPDI for
  flashing. Student-facing build/flash instructions in `firmware/README`.
- Board, firmware, and art all live under git in one repo.

## Verification & testing strategy

Hardware errors are expensive once fabbed, so verify in this order before
ordering boards:

1. **ERC** on the schematic (no unconnected/conflicting nets).
2. **DRC** on the board (clearances, keepout ring honored, drill sizes).
3. **Gerber + drill export** via `kicad-cli`; eyeball in a gerber viewer.
4. **Firmware bring-up on a test ATtiny1616** (breadboard/adapter): compile, flash,
   run `blink-test` to confirm the pin map, then run the example animations.
5. Only after the above pass: order the 4 boards + parts in one batch.

Run-time error handling is minimal by nature (battery toy): rely on the MCU's
brown-out behavior; watchdog optional. No networking, no persistence.

## Cost (rough, per medal)

| Item | ~Cost |
|---|---|
| ATtiny1616 | €1.20 |
| 8 LEDs + 8 resistors | €0.20 |
| CR2032 holder + slide switch + caps | €0.70 |
| CR2032 cell | €0.30 |
| ENIG PCB (share of batch) | €2–4 |
| Jump ring + lanyard | €0.50 |
| **Per medal** | **~€5–7** |
| **4 medals incl. shipping / fab minimums** | **~€25–35** |

## Build order

1. KiCad schematic (MCU, power, switch, 8 LEDs + resistors, decoupling, UPDI pads).
2. Board outline (round + lanyard hole + keepout) and component placement (LED ring).
3. Import silkscreen art (SVG → KiCad).
4. ERC → DRC → gerber/drill export via `kicad-cli`.
5. Firmware: animation framework, examples, `blink-test`, rank patterns; bring-up on
   a test chip.
6. Order 4 boards + parts in one batch.
7. Solder, mount jump ring + lanyard, flash final units (rank build per medal).

## Out of scope (YAGNI)

- Touch pad / button input (power-up only).
- Addressable RGB LEDs.
- Colored solder mask / per-rank board variants.
- Networking or any IoT connectivity (the "IoT" is the course context, not a feature).
- Host-side animation simulator.
