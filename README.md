# KdG IoT Ping Pong Medal

PCB-as-medal for the KdG Graduaat IoT ping pong tournament. 4 identical round
medals; an ATtiny1616 drives an 8-LED ring animation on power-up. Students
reflash the chip as an exercise.

See `docs/superpowers/specs/2026-06-02-kdg-iot-ping-pong-medal-design.md` for the design
and `docs/superpowers/plans/2026-06-02-kdg-iot-ping-pong-medal.md` for the build plan.

## Layout
- `hardware/` — KiCad project (schematic, board)
- `hardware/art/` — medal-face silkscreen SVG
- `firmware/medal/` — megaTinyCore sketch + animation core
- `firmware/test/` — host unit tests for the animation core
- `bom/` — parts list with supplier numbers and per-medal cost
- `fab/` — gerbers + drill, exported via kicad-cli

## Build order
See the implementation plan. Short version: firmware (host-testable) → KiCad
schematic → board → art → DRC/gerbers → order 4 boards → solder → flash.
