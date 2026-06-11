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

## Build + flash (the easy way, Windows)

`flash.ps1` wraps compile + upload, including the per-medal rank and the wiring
self-test. Two supported programmers — an Arduino Uno running the vendored
jtag2updi sketch (default; see `../hardware/cs/medalv2/BUILD_GUIDE.md` for the
jig) or a 3.3 V SerialUPDI adapter. Wiring diagrams are in the script header.

```powershell
.\flash.ps1 -Port COM7 -BurnFuses -Test   # first flash on a fresh chip (fuses) + LED self-test
.\flash.ps1 -Port COM7 -Rank 1            # medal firmware: rank = victory pulses
```

## Build + flash (manual)

The board runs at **10 MHz internal** (in spec down to 2.7 V — a CR2032 sits
around 3.2 V; 20 MHz needs ≥4.5 V). On a fresh chip, burn the fuses once with
`arduino-cli burn-bootloader`.

```
arduino-cli compile --fqbn megaTinyCore:megaavr:atxy6:chip=1616,clock=10internal firmware/medal
```

SerialUPDI wiring: adapter TX --[4.7kΩ]--> UPDI, adapter RX also to UPDI, plus
3V3 and GND to the board's VCC/GND pads (battery out while flashing). Find the
port with `arduino-cli board list`, then:

```
arduino-cli upload -p <PORT> --fqbn megaTinyCore:megaavr:atxy6:chip=1616,clock=10internal -P serialupdi firmware/medal
```

## Per-medal rank

`flash.ps1 -Rank N` (or edit `RANK` in `medal/config.h`): the medal plays N
victory pulses on power-up before the spin.

## Self-test

`flash.ps1 -Test` (or set `BLINK_TEST 1` in `config.h`): each LED lights in
turn to verify wiring and the pin map.

## Edit the animation

Students change `spin_frame` / `pulse_frame` in `medal/animations.cpp`, re-run the
host tests, then re-flash.
