# Design

A PCB-as-medal for the KdG Graduaat IoT ping-pong tournament. The board *is* the
medal: a round PCB hangs from a lanyard, an ATtiny1616 drives an 8-LED ring
animation on power-up, and students reflash the chip as a hands-on exercise.
All boards are identical; rank is differentiated after fabrication.

## Key decisions

| Area | Decision |
|---|---|
| Form | Round PCB, 45 mm diameter, ENIG finish (gold copper faces) |
| Lanyard | 4 mm hole near top edge, keepout ring (no copper/traces) around it |
| Power | CR2032 coin cell + holder, slide switch in series with VCC |
| MCU | ATtiny1616 (20-pin SOIC), runs directly off the coin cell |
| LEDs | 8 single-color LEDs in a ring, direct GPIO drive, one 470 Ω series resistor each |
| Trigger | Power-up only: play animation ~12 s, then deep sleep; flip the switch to replay |
| Flashing | UPDI (Arduino Uno running jtag2updi, or a 3.3 V SerialUPDI adapter); megaTinyCore |
| Clock | 10 MHz internal — in spec down to 2.7 V (20 MHz needs ≥4.5 V; the cell sits ~3.2 V) |
| Rank | Applied after fab: ribbon color, firmware pulse count, sharpie box on the back |

## Hardware architecture

Single round PCB, 45 mm diameter. 4 mm lanyard hole near the top with a keepout
ring — no copper, traces, or components inside it so the jump ring cannot short
or chafe anything.

- **MCU — ATtiny1616 (SOIC-20).** Runs directly off the coin cell; its
  1.8–5.5 V range covers a fresh-to-flat CR2032. PA0 is reserved for UPDI.
- **Power.** CR2032 holder on the back, slide switch in series with VCC so the
  off position is true zero drain. 100 nF decoupling at the MCU plus a 10 µF
  bulk cap for LED current peaks.
- **LEDs.** 8 LEDs near the rim, each direct-driven from its own GPIO through a
  470 Ω resistor (a few mA each — visible but gentle on the cell). Direct drive,
  not charlieplexing, keeps the firmware beginner-friendly: students can PWM
  each LED independently.
- **Programming.** Three pads — GND / VCC / UPDI — as an unpopulated 1×3 header
  (J1) on the back for reflashing.

**Current budget.** A CR2032 (~220 mAh) comfortably sources a few mA sustained.
Animations keep only a few LEDs lit at any instant (chase/comet patterns), and
after the show window the MCU power-downs to µA-range sleep.

## Firmware architecture

The firmware splits in two so the interesting part is testable without hardware:

- **Animation core** (`firmware/medal/animations.h/.cpp`) — pure C++17, no
  Arduino dependencies. Computes a *frame*: 8 brightness values (0–255). Unit
  tests run on the host (`firmware/test/`).
- **On-target renderer** (`firmware/medal/medal.ino`) — bit-banged software PWM
  over the 8 pins, plays the rank intro + spin animation for `SHOW_MS`, then
  enters power-down sleep.

Students normally edit only `config.h` (rank, show length, self-test flag) or
the animation functions, re-run the host tests, and re-flash.

### Firmware ↔ hardware pin-map contract

The schematic and the firmware both use this exact mapping (megaTinyCore pin
names, ATtiny1616 SOIC-20). If you change it in one place, change it in both.

| LED | megaTinyCore pin | SOIC-20 phys. pin |
|----|------------------|-------------------|
| LED0 | `PIN_PA1` | 17 |
| LED1 | `PIN_PA2` | 18 |
| LED2 | `PIN_PA3` | 19 |
| LED3 | `PIN_PA4` | 2 |
| LED4 | `PIN_PA5` | 3 |
| LED5 | `PIN_PA6` | 4 |
| LED6 | `PIN_PA7` | 5 |
| LED7 | `PIN_PB0` | 11 |

Each LED is wired GPIO → resistor → anode, cathode → GND (HIGH = on). `PA0`
(phys. pin 16) is UPDI only — never an LED.

## Rank differentiation (identical boards)

All boards share one set of gerbers. Rank is layered on afterwards:

1. **Ribbon color** per rank — primary differentiator, zero board cost.
2. **Firmware rank** — `-Rank N` flashes N victory pulses before the spin.
3. **Silkscreen box** on the back ("PLACE __/4") to mark with a marker.

## Verification before ordering

Hardware errors are expensive once fabbed, so in order: ERC on the schematic →
DRC on the board → gerber export + visual inspection → firmware bring-up on a
real ATtiny1616 (the `-Test` self-test verifies the pin map) → only then the
batch order.

## Out of scope

Touch/button input, addressable RGB LEDs, per-rank board variants, any actual
networking (the "IoT" is the course context, not a feature), host-side
animation simulator.
