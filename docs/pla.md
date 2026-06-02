# KdG IoT Ping Pong Medal

PCB-as-medal for the KdG Graduaat IoT ping pong tournament. The board is the medal. A lanyard hangs through a top hole. A microcontroller drives LED animations. Students reflash the chip as an exercise.

## Decisions locked

- Quantity: 4 medals
- Type: microcontroller, LED animations, student-reflashable
- Form: round PCB, ~45 mm, ENIG finish for gold-tone copper faces
- Lanyard: 4 mm hole near the top edge, keepout ring around the hole
- Power: CR2032 coin cell with holder, slide switch

## Open decisions (resolve first)

- Chip family:
  - tinyAVR (ATtiny412 or ATtiny1616): Arduino-friendly, UPDI flashing, easiest for student reflash
  - CH32V003: RISC-V, ~0.10 EUR, needs a WCH-LinkE, fits the low-cost IoT theme
- LED layout: ring of 6 to 8 plain LEDs driven by GPIO, or 2 to 3 addressable WS2812
- Input: copper touch pad to trigger the animation, or animate on power-up only

## Deliverables

- `hardware/` KiCad project (schematic, board, gerbers)
- `hardware/art/` medal face silkscreen as SVG (paddle, ball, "KdG IoT Ping Pong", rank)
- `firmware/` source plus build and flash instructions
- `bom/` parts list with supplier numbers and per-medal cost
- `fab/` gerber export ready for JLCPCB or PCBWay

## Build order

1. Pick chip, LED layout, input method
2. Schematic in KiCad
3. Board outline (round plus lanyard hole) and part placement
4. Silkscreen art import
5. DRC, then gerber export via `kicad-cli`
6. Firmware: write, compile, flash to a test chip
7. Order 4 boards plus parts in one batch
8. Solder, mount jump ring and lanyard, flash final units

## Toolchain notes

- KiCad: `kicad-cli` for DRC and gerber export, `pcbnew` Python API for scripted board edits
- Firmware: tinyAVR uses megaTinyCore plus UPDI; CH32V003 uses ch32v003fun or PlatformIO
- Keep board, firmware, and art under git in one repo

## Constraints

- Cheap at 4 units: hand-solder friendly, common parts, single fab order
- Coin cell budget: low average current, sleep between animations