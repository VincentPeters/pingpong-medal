# Medal firmware

ATtiny1616 + megaTinyCore. The animation core (`medal/animations.h/.cpp`) is pure
C++ and is unit-tested on the host; `medal/medal.ino` renders frames with software
PWM and sleeps after `SHOW_MS`.

## Host unit tests (no hardware needed)

Requires `clang++` (LLVM) on PATH. From the repo root:

```
sh firmware/test/run-tests.sh
```

Expected: `ALL TESTS PASSED`.

## Build

```
arduino-cli compile --fqbn megaTinyCore:megaavr:atxy6:chip=1616,clock=20internal firmware/medal
```

## Flash (SerialUPDI)

Wire a USB-serial adapter: TX --[4.7kΩ]--> UPDI, also connect adapter RX to UPDI,
plus VCC and GND to the board's UPDI/VCC/GND pads. Find the port with
`arduino-cli board list`, then:

```
arduino-cli upload -p <PORT> --fqbn megaTinyCore:megaavr:atxy6:chip=1616,clock=20internal -P serialupdi firmware/medal
```

## Per-medal rank

Edit `medal/config.h`: set `RANK` to 1, 2, 3, or 4 before flashing each medal.
The medal plays that many victory pulses on power-up.

## Self-test

Set `BLINK_TEST 1` in `config.h`, flash, and each LED lights in turn to verify wiring.

## Edit the animation

Students change `spin_frame` / `pulse_frame` in `medal/animations.cpp`, re-run the
host tests, then re-flash.
