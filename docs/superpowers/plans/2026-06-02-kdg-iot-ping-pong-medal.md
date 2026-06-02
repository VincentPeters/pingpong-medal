# KdG IoT Ping Pong Medal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build 4 identical round PCB medals — an ATtiny1616 drives an 8-LED ring animation on power-up — with a complete KiCad project, student-reflashable firmware, artwork, BOM, and fab-ready gerbers.

**Architecture:** One round ~45 mm ENIG PCB. ATtiny1616 runs directly off a CR2032 (via slide switch), direct-drives 8 amber LEDs in a ring through individual resistors, plays an animation on power-up, then deep-sleeps. Firmware splits into a *pure, host-testable animation core* (computes per-LED brightness frames) and a *thin on-target renderer* (software PWM + sleep). Hardware design is verified by KiCad ERC/DRC and gerber inspection before a single batch fab order.

**Tech Stack:** KiCad 8/9 (`kicad-cli` for ERC/DRC/gerber export), megaTinyCore + `arduino-cli` (firmware, SerialUPDI flashing), C++17 + clang for host unit tests, SVG for silkscreen art.

**Firmware ↔ hardware contract (the LED pin map).** Both the schematic (Phase 3) and the firmware (Phase 1–2) MUST use this exact mapping. ATtiny1616 in SOIC-20, megaTinyCore pin names:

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

`PA0` (phys. pin 16) is reserved for UPDI — never used for an LED. Each LED is wired **GPIO → resistor → LED anode → LED cathode → GND** (GPIO HIGH = LED on, sourcing ~2–3 mA).

---

## Prerequisites & Toolchain (Phase 0)

### Task 0.1: Create the repository skeleton

**Files:**
- Create: `README.md`, `firmware/medal/`, `firmware/test/`, `hardware/art/`, `bom/`, `fab/` (directories)

- [ ] **Step 1: Create the directory tree and placeholder keep files**

Run (PowerShell):
```powershell
cd C:\Users\me\Development\projects\pingpong-medal
New-Item -ItemType Directory -Force firmware\medal, firmware\test, hardware\art, bom, fab | Out-Null
```

- [ ] **Step 2: Write `README.md`**

```markdown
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
```

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "chore: scaffold repo directory structure"
```

### Task 0.2: Install a host C++ compiler (for firmware unit tests)

**Files:** none (environment setup)

- [ ] **Step 1: Install LLVM/clang via winget**

Run (PowerShell):
```powershell
winget install -e --id LLVM.LLVM
```
If `winget` is unavailable, install MSYS2 (`winget install -e --id MSYS2.MSYS2`) and `pacman -S mingw-w64-ucrt-x86_64-gcc`, then use `g++` in place of `clang++` in later steps.

- [ ] **Step 2: Open a NEW terminal (to pick up PATH) and verify**

Run:
```powershell
clang++ --version
```
Expected: prints a clang version line (e.g. `clang version 18.x`). If "not found", add `C:\Program Files\LLVM\bin` to PATH and reopen the terminal.

### Task 0.3: Install KiCad and put `kicad-cli` on PATH

**Files:** none (environment setup)

- [ ] **Step 1: Install KiCad via winget**

Run (PowerShell):
```powershell
winget install -e --id KiCad.KiCad
```

- [ ] **Step 2: Verify `kicad-cli` (full path) works**

Run (PowerShell — adjust version folder if different):
```powershell
& "C:\Program Files\KiCad\9.0\bin\kicad-cli.exe" version
```
Expected: prints a version (e.g. `9.0.x`). Add `C:\Program Files\KiCad\9.0\bin` to PATH so `kicad-cli` is callable directly, then reopen the terminal and run `kicad-cli version` to confirm.

### Task 0.4: Install the megaTinyCore board package

**Files:** none (environment setup)

- [ ] **Step 1: Add the megaTinyCore board index and install the core**

Run:
```bash
arduino-cli config init --overwrite
arduino-cli config add board_manager.additional_urls http://drazzy.com/package_drazzy.com_index.json
arduino-cli core update-index
arduino-cli core install megaTinyCore:megaavr
```

- [ ] **Step 2: Discover the exact FQBN for the ATtiny1616 and record it**

Run:
```bash
arduino-cli board listall | grep -i 1616
```
Expected: a line mapping a board name to an FQBN under `megaTinyCore:megaavr:`. Record that FQBN (referred to below as `<FQBN>`, e.g. `megaTinyCore:megaavr:atxy6` with `chip=1616` menu option — use exactly what this command prints).

---

## Firmware: Animation Core (Phase 1 — host-testable, TDD)

The animation core is pure C++17 with no Arduino dependencies, so it compiles and unit-tests on the host. It computes a *frame*: 8 brightness values (0–255), one per LED.

### Task 1.1: Define the animation core interface

**Files:**
- Create: `firmware/medal/animations.h`

- [ ] **Step 1: Write the header**

```cpp
// firmware/medal/animations.h
// Pure animation logic — NO Arduino.h. Compiles on host and on target.
#pragma once
#include <stdint.h>

constexpr uint8_t NUM_LEDS = 8;

// Clockwise "comet": a bright lead LED with a short fading tail, advancing one
// LED position every (period_ms / NUM_LEDS). Fills out[0..NUM_LEDS-1] with
// brightness 0..255. At most 3 LEDs are lit at once (keeps coin-cell current low).
void spin_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Synchronized triangle-wave pulse: all LEDs share one brightness that ramps
// 0 -> 255 over the first half of period_ms and 255 -> 0 over the second half.
void pulse_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);
```

- [ ] **Step 2: Commit**

```bash
git add firmware/medal/animations.h
git commit -m "feat(fw): define animation core interface"
```

### Task 1.2: Host test harness + first failing test for `spin_frame`

**Files:**
- Create: `firmware/test/test_main.cpp`

- [ ] **Step 1: Write the failing test**

```cpp
// firmware/test/test_main.cpp
#include "../medal/animations.h"
#include <cstdio>
#include <cstdlib>

static int g_failures = 0;
#define CHECK(cond) do { \
  if (!(cond)) { printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond); g_failures++; } \
} while (0)

static void test_spin_lead_position() {
  uint8_t f[NUM_LEDS];
  // period 800ms over 8 LEDs => 100ms per step.
  spin_frame(0, 800, f);
  CHECK(f[0] == 255);            // lead at LED0 at t=0
  CHECK(f[7] == 90);             // one-step tail
  CHECK(f[6] == 25);             // two-step tail
  CHECK(f[1] == 0 && f[2] == 0); // ahead of the comet is dark

  spin_frame(100, 800, f);
  CHECK(f[1] == 255);            // lead advanced to LED1
  CHECK(f[0] == 90);
}

int main() {
  test_spin_lead_position();
  if (g_failures == 0) { printf("ALL TESTS PASSED\n"); return 0; }
  printf("%d FAILURE(S)\n", g_failures); return 1;
}
```

- [ ] **Step 2: Run it to verify it fails (link error — `spin_frame` undefined)**

Run:
```bash
clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest
```
Expected: FAIL — compile/link error `undefined reference to spin_frame` (and `animations.cpp` does not exist yet). This confirms the test is wired to the not-yet-written implementation.

- [ ] **Step 3: Commit the test**

```bash
git add firmware/test/test_main.cpp
git commit -m "test(fw): failing test for spin_frame comet"
```

### Task 1.3: Implement `spin_frame`

**Files:**
- Create: `firmware/medal/animations.cpp`

- [ ] **Step 1: Write the minimal implementation**

```cpp
// firmware/medal/animations.cpp
#include "animations.h"

void spin_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;
  if (period_ms == 0) { out[0] = 255; return; }
  uint32_t phase = t_ms % period_ms;
  uint8_t pos = (uint8_t)((phase * NUM_LEDS) / period_ms);  // 0..NUM_LEDS-1
  const uint8_t tail[3] = {255, 90, 25};
  for (uint8_t k = 0; k < 3; k++) {
    uint8_t idx = (uint8_t)((pos + NUM_LEDS - k) % NUM_LEDS);
    out[idx] = tail[k];
  }
}

void pulse_frame(uint32_t /*t_ms*/, uint32_t /*period_ms*/, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;  // stub until Task 1.5
}
```

- [ ] **Step 2: Build and run — verify the spin test passes**

Run:
```bash
mkdir -p build && clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest && ./build/fwtest
```
Expected: `ALL TESTS PASSED`.

- [ ] **Step 3: Commit**

```bash
git add firmware/medal/animations.cpp
git commit -m "feat(fw): implement spin_frame comet animation"
```

### Task 1.4: Failing test for `pulse_frame`

**Files:**
- Modify: `firmware/test/test_main.cpp`

- [ ] **Step 1: Add the failing test and call it from main**

Add this function above `main()`:
```cpp
static void test_pulse_triangle() {
  uint8_t f[NUM_LEDS];
  pulse_frame(0, 1000, f);
  CHECK(f[0] == 0);                       // starts dark
  for (int i = 1; i < NUM_LEDS; i++) CHECK(f[i] == f[0]);  // all LEDs equal

  pulse_frame(500, 1000, f);
  CHECK(f[0] == 255);                     // peak at half period

  pulse_frame(250, 1000, f);
  CHECK(f[0] > 120 && f[0] < 135);        // ~half brightness on the up-ramp
}
```
Add `test_pulse_triangle();` as the first line of `main()`.

- [ ] **Step 2: Run to verify it fails**

Run:
```bash
clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest && ./build/fwtest
```
Expected: FAIL — `pulse_frame` stub returns 0 so the peak/half-brightness checks fail.

- [ ] **Step 3: Commit**

```bash
git add firmware/test/test_main.cpp
git commit -m "test(fw): failing test for pulse_frame triangle wave"
```

### Task 1.5: Implement `pulse_frame`

**Files:**
- Modify: `firmware/medal/animations.cpp`

- [ ] **Step 1: Replace the `pulse_frame` stub with the real implementation**

```cpp
void pulse_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  uint8_t level = 0;
  if (period_ms > 0) {
    uint32_t phase = t_ms % period_ms;
    uint32_t half = period_ms / 2;
    uint32_t up = (phase < half) ? phase : (period_ms - phase);
    level = (uint8_t)((up * 255) / half);
  }
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = level;
}
```

- [ ] **Step 2: Build and run — all tests pass**

Run:
```bash
clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest && ./build/fwtest
```
Expected: `ALL TESTS PASSED`.

- [ ] **Step 3: Commit**

```bash
git add firmware/medal/animations.cpp
git commit -m "feat(fw): implement pulse_frame triangle wave"
```

---

## Firmware: On-Target Sketch (Phase 2 — verified on a test ATtiny1616)

These tasks need a physical ATtiny1616 (a bare chip on a SOIC breakout, or any ATtiny1616 dev board) and a SerialUPDI adapter (a USB-to-serial dongle with a 4.7 kΩ resistor between TX and the RX/UPDI line). They are independent of the medal PCB.

### Task 2.1: The renderer (software PWM) and main sketch

**Files:**
- Create: `firmware/medal/medal.ino`
- Create: `firmware/medal/config.h`

- [ ] **Step 1: Write `config.h` (the only file students normally edit)**

```cpp
// firmware/medal/config.h
#pragma once
// 1 = run the wiring self-test (each LED lights in turn). 0 = run the medal animation.
#define BLINK_TEST 0
// Medal rank 1..4: number of victory pulses played before the spin animation.
#define RANK 1
// How long the animation plays (ms) before the medal goes to sleep.
#define SHOW_MS 12000UL
```

- [ ] **Step 2: Write `medal.ino`**

```cpp
// firmware/medal/medal.ino  — megaTinyCore, ATtiny1616
#include <Arduino.h>
#include <avr/sleep.h>
#include "animations.h"
#include "config.h"

// LED pin map — MUST match the schematic (see plan header contract).
static const uint8_t LED_PINS[NUM_LEDS] = {
  PIN_PA1, PIN_PA2, PIN_PA3, PIN_PA4, PIN_PA5, PIN_PA6, PIN_PA7, PIN_PB0
};

// Display one frame for ~frame_ms using bit-banged software PWM (256 steps).
static void show_frame(const uint8_t b[NUM_LEDS], uint16_t frame_ms) {
  uint32_t end = millis() + frame_ms;
  while ((int32_t)(end - millis()) > 0) {
    for (uint16_t step = 0; step < 256; step++) {
      for (uint8_t i = 0; i < NUM_LEDS; i++) {
        digitalWrite(LED_PINS[i], (b[i] > step) ? HIGH : LOW);
      }
    }
  }
}

static void all_off() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) digitalWrite(LED_PINS[i], LOW);
}

static void sleep_forever() {
  all_off();
  for (uint8_t i = 0; i < NUM_LEDS; i++) pinMode(LED_PINS[i], INPUT); // minimize draw
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  sleep_enable();
  sleep_cpu();            // no wake source configured: replay by toggling the switch
  while (1) {}
}

void setup() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) { pinMode(LED_PINS[i], OUTPUT); digitalWrite(LED_PINS[i], LOW); }

#if BLINK_TEST
  for (;;) {
    for (uint8_t i = 0; i < NUM_LEDS; i++) {
      all_off(); digitalWrite(LED_PINS[i], HIGH); delay(200);
    }
  }
#else
  uint8_t f[NUM_LEDS];
  // Intro: RANK victory pulses.
  for (uint8_t p = 0; p < RANK; p++) {
    uint32_t t0 = millis();
    while (millis() - t0 < 700) { pulse_frame(millis() - t0, 700, f); show_frame(f, 8); }
  }
  // Main: spinning comet until SHOW_MS elapses.
  uint32_t start = millis();
  while (millis() - start < SHOW_MS) { spin_frame(millis() - start, 800, f); show_frame(f, 8); }
  sleep_forever();
#endif
}

void loop() {}
```

- [ ] **Step 3: Commit**

```bash
git add firmware/medal/medal.ino firmware/medal/config.h
git commit -m "feat(fw): on-target sketch with software-PWM renderer and sleep"
```

### Task 2.2: Compile the sketch for the ATtiny1616

**Files:** none (build verification)

- [ ] **Step 1: Compile with the FQBN discovered in Task 0.4**

Run (substitute the exact `<FQBN>` recorded earlier):
```bash
arduino-cli compile --fqbn <FQBN> firmware/medal
```
Expected: `Sketch uses ... bytes` with no errors. If it complains about clock/menu options, append them as printed by `arduino-cli board details --fqbn <FQBN>` (e.g. `...:chip=1616,clock=20internal`).

- [ ] **Step 2: Commit any FQBN notes into the firmware README (created in Task 2.5)** — skip if README not yet present; recorded there in Task 2.5.

### Task 2.3: Flash `blink-test` to a real chip and verify each LED

**Files:**
- Modify: `firmware/medal/config.h` (temporarily set `BLINK_TEST 1`)

- [ ] **Step 1: Set `BLINK_TEST` to 1**

In `firmware/medal/config.h`, change `#define BLINK_TEST 0` to `#define BLINK_TEST 1`.

- [ ] **Step 2: Identify the serial port of the SerialUPDI adapter**

Run:
```bash
arduino-cli board list
```
Expected: lists a COM port (e.g. `COM5`) for the USB-serial adapter. Record it as `<PORT>`.

- [ ] **Step 3: Upload via SerialUPDI**

Run (discover the exact programmer id first with `arduino-cli upload -h` if needed; megaTinyCore's SerialUPDI programmer is `serialupdi`):
```bash
arduino-cli upload -p <PORT> --fqbn <FQBN> -P serialupdi firmware/medal
```
Expected: upload completes; on the test chip each of the 8 LED outputs (PA1–PA7, PB0) goes HIGH in sequence for 200 ms. Probe with an LED+resistor or a logic analyzer if no LEDs are wired yet. Confirms the pin map matches reality.

- [ ] **Step 4: Revert `BLINK_TEST` to 0**

In `firmware/medal/config.h`, change `#define BLINK_TEST 1` back to `#define BLINK_TEST 0`.

- [ ] **Step 5: Commit (config back to 0; this records the verified state)**

```bash
git add firmware/medal/config.h
git commit -m "test(fw): verify LED pin map on hardware via blink-test"
```

### Task 2.4: Flash the animation and confirm behavior

**Files:** none (hardware verification)

- [ ] **Step 1: Upload the animation build**

Run:
```bash
arduino-cli upload -p <PORT> --fqbn <FQBN> -P serialupdi firmware/medal
```
Expected: on reset, the chip plays `RANK` (=1) pulse(s) then a spinning comet for `SHOW_MS`, then goes dark (sleep). Toggling power replays it.

- [ ] **Step 2: Measure sleep current (optional but recommended)**

With a multimeter in series, confirm post-`SHOW_MS` current is in the µA range. If it isn't, verify all LED pins are set to `INPUT` in `sleep_forever()`.

### Task 2.5: Firmware README (build + flash + rank instructions for students)

**Files:**
- Create: `firmware/README.md`

- [ ] **Step 1: Write the README**

```markdown
# Medal firmware

ATtiny1616 + megaTinyCore. The animation core (`medal/animations.h/.cpp`) is pure
C++ and is unit-tested on the host; `medal/medal.ino` renders frames with software
PWM and sleeps after `SHOW_MS`.

## Host unit tests (no hardware needed)
```
clang++ -std=c++17 firmware/test/test_main.cpp firmware/medal/animations.cpp -o build/fwtest && ./build/fwtest
```
Expected: `ALL TESTS PASSED`.

## Build
```
arduino-cli compile --fqbn <FQBN> firmware/medal
```
Replace `<FQBN>` with the value from `arduino-cli board listall | grep -i 1616`.

## Flash (SerialUPDI)
Wire a USB-serial adapter: TX --[4.7kΩ]--> UPDI, also connect adapter RX to UPDI,
plus VCC and GND to the board's UPDI/VCC/GND pads. Then:
```
arduino-cli upload -p <PORT> --fqbn <FQBN> -P serialupdi firmware/medal
```

## Per-medal rank
Edit `medal/config.h`: set `RANK` to 1, 2, 3, or 4 before flashing each medal.
The medal plays that many victory pulses on power-up.

## Self-test
Set `BLINK_TEST 1` in `config.h`, flash, and each LED lights in turn to verify wiring.

## Edit the animation
Students change `spin_frame` / `pulse_frame` in `medal/animations.cpp`, re-run the
host tests, then re-flash.
```
(Replace the `<FQBN>` / `<PORT>` placeholders in this README with the real values you recorded.)

- [ ] **Step 2: Commit**

```bash
git add firmware/README.md
git commit -m "docs(fw): build, flash, and rank instructions"
```

---

## Hardware: KiCad Schematic (Phase 3 — verified by ERC)

KiCad work is done in the GUI; verification is via `kicad-cli`. Use these exact components and nets.

### Task 3.1: Create the KiCad project

**Files:**
- Create: `hardware/medal.kicad_pro`, `hardware/medal.kicad_sch`, `hardware/medal.kicad_pcb` (via KiCad GUI)

- [ ] **Step 1: New project**

In KiCad: File → New Project → save as `hardware/medal` (creates `medal.kicad_pro`, `.kicad_sch`, `.kicad_pcb`).

- [ ] **Step 2: Commit the empty project**

```bash
git add hardware/medal.kicad_pro hardware/medal.kicad_sch hardware/medal.kicad_pcb
git commit -m "feat(hw): create empty KiCad project"
```

### Task 3.2: Place components and wire the schematic

**Files:**
- Modify: `hardware/medal.kicad_sch` (via Schematic Editor)

Place these symbols and assign footprints:

| Ref | Symbol | Value | Footprint |
|----|--------|-------|-----------|
| U1 | ATtiny1616 (MCU_Microchip_ATtiny:ATtiny1616-S) | ATtiny1616 | SOIC-20W |
| D0–D7 | Device:LED | amber, Vf≈2.0V | LED_SMD:LED_0805 |
| R1–R8 | Device:R | 470 | Resistor_SMD:R_0805 |
| C1 | Device:C | 100nF | Capacitor_SMD:C_0805 |
| C2 | Device:C | 10µF | Capacitor_SMD:C_0805 |
| SW1 | Switch:SW_SPDT | slide | (chosen slide-switch footprint, e.g. SS-12D00) |
| BT1 | Device:Battery_Cell | CR2032 | (CR2032 holder footprint, e.g. Keystone 3034) |
| J1 | Connector:Conn_01x03_Pin | UPDI/VCC/GND | PinHeader_1x03_P2.54 (unpopulated) |

- [ ] **Step 1: Wire power**

- `BT1 +` → `SW1` common; `SW1` throw → net **VCC**; `BT1 -` → net **GND**.
- `U1` VDD (pin 1) → **VCC**; `U1` GND (pin 20) → **GND**.
- `C1` (100nF) across VCC/GND next to U1; `C2` (10µF) across VCC/GND at the battery.

- [ ] **Step 2: Wire the 8 LEDs per the pin-map contract**

For each LED *n*, wire `U1.<pin>` → `R(n+1)` → `D(n).anode`, and `D(n).cathode` → **GND**:

| LED | U1 pin (megaTinyCore / phys) | Resistor | 
|----|------------------------------|----------|
| D0 | PA1 / 17 | R1 |
| D1 | PA2 / 18 | R2 |
| D2 | PA3 / 19 | R3 |
| D3 | PA4 / 2  | R4 |
| D4 | PA5 / 3  | R5 |
| D5 | PA6 / 4  | R6 |
| D6 | PA7 / 5  | R7 |
| D7 | PB0 / 11 | R8 |

- [ ] **Step 3: Wire the UPDI header J1**

- `J1.1` → **UPDI** net → `U1` PA0 (phys. pin 16).
- `J1.2` → **VCC**; `J1.3` → **GND**.

- [ ] **Step 4: Annotate and assign footprints** (Tools → Annotate, then Assign Footprints to match the table).

- [ ] **Step 5: Run ERC from the CLI**

Run:
```bash
kicad-cli sch erc --output fab/erc-report.txt hardware/medal.kicad_sch
```
Expected: report shows **0 errors**. Resolve any unconnected-pin or power-input warnings (add a PWR_FLAG on VCC/GND if KiCad asks). Re-run until clean.

- [ ] **Step 6: Commit**

```bash
git add hardware/medal.kicad_sch fab/erc-report.txt
git commit -m "feat(hw): complete schematic, ERC clean"
```

---

## Hardware: KiCad Board (Phase 4 — verified by DRC)

### Task 4.1: Round board outline + lanyard hole + keepout

**Files:**
- Modify: `hardware/medal.kicad_pcb` (via PCB Editor)

- [ ] **Step 1: Draw the outline**

On the `Edge.Cuts` layer, draw a circle centered at a convenient origin, **radius 22.5 mm** (≈45 mm diameter).

- [ ] **Step 2: Lanyard hole + keepout**

- Add a 4 mm non-plated mounting hole (footprint `MountingHole:MountingHole_4.0mm`) centered ~3 mm below the top edge of the circle.
- Add a `Rule Area` (keepout) — a circle ~9 mm diameter around the hole — with "Keep out copper", "tracks", and "footprints" enabled, on all copper layers.

- [ ] **Step 3: Commit**

```bash
git add hardware/medal.kicad_pcb
git commit -m "feat(hw): round outline, 4mm lanyard hole, keepout ring"
```

### Task 4.2: Place parts and route

**Files:**
- Modify: `hardware/medal.kicad_pcb` (via PCB Editor)

- [ ] **Step 1: Place the LED ring**

Arrange D0–D7 evenly on a circle of radius ~17 mm, in index order clockwise starting near the top (but clear of the keepout). Put each resistor next to its LED. Place U1 centered, BT1 holder + SW1 on the back, J1 (UPDI pads) on the back near the rim.

- [ ] **Step 2: Route**

Route all nets (VCC, GND, UPDI, 8 LED nets). Use a GND copper pour on the back layer. Keep all copper out of the keepout ring. Net-class width ≥0.25 mm is fine at these currents.

- [ ] **Step 3: Run DRC from the CLI**

Run:
```bash
kicad-cli pcb drc --output fab/drc-report.txt hardware/medal.kicad_pcb
```
Expected: **0 errors** (no unrouted nets, no clearance violations, keepout respected). Fix and re-run until clean.

- [ ] **Step 4: Commit**

```bash
git add hardware/medal.kicad_pcb fab/drc-report.txt
git commit -m "feat(hw): place + route board, DRC clean"
```

---

## Artwork (Phase 5)

### Task 5.1: Create the medal-face silkscreen SVG

**Files:**
- Create: `hardware/art/medal-face.svg`

- [ ] **Step 1: Create the artwork**

In Inkscape (or any SVG editor), create `hardware/art/medal-face.svg` sized to the 45 mm board. Include, as filled black paths (single color = silkscreen):
- A ping-pong paddle + ball motif in the center.
- Text "KdG IoT Ping Pong" curved or stacked, clear of the LED ring (radius 17 mm) and the keepout.
- A small empty "rank box" (e.g. a 6 mm circle or rounded rectangle) on the **back** silkscreen to mark 1–4 by hand later.
Keep all art ≥1 mm inside the board edge and out of the keepout ring.

- [ ] **Step 2: Commit**

```bash
git add hardware/art/medal-face.svg
git commit -m "feat(art): medal-face silkscreen SVG"
```

### Task 5.2: Import art onto the silkscreen layer

**Files:**
- Modify: `hardware/medal.kicad_pcb`

- [ ] **Step 1: Import**

In PCB Editor: File → Import → Graphics, choose `hardware/art/medal-face.svg`, target layer `F.Silkscreen` (front motif/text) and `B.Silkscreen` (rank box). Scale to fit the 45 mm board; align to the board origin.

- [ ] **Step 2: Re-run DRC (silk-over-pad / off-board checks)**

Run:
```bash
kicad-cli pcb drc --output fab/drc-report.txt hardware/medal.kicad_pcb
```
Expected: 0 errors. Nudge silk off any pads if flagged.

- [ ] **Step 3: Commit**

```bash
git add hardware/medal.kicad_pcb fab/drc-report.txt
git commit -m "feat(hw): import silkscreen art, DRC clean"
```

---

## Fab Export & BOM (Phase 6)

### Task 6.1: Export gerbers + drill

**Files:**
- Create: `fab/gerbers/` (output), `fab/medal-gerbers.zip`

- [ ] **Step 1: Export gerbers and drill files**

Run:
```bash
kicad-cli pcb export gerbers --output fab/gerbers/ hardware/medal.kicad_pcb
kicad-cli pcb export drill --output fab/gerbers/ hardware/medal.kicad_pcb
```
Expected: a set of `.gst/.gbr/.drl` files under `fab/gerbers/`.

- [ ] **Step 2: Inspect the gerbers visually**

Open the folder in KiCad's Gerber Viewer (`gerbview`). Confirm: round outline, lanyard hole, keepout has no copper, silkscreen legible, 8 LED ring present. 

- [ ] **Step 3: Zip for the fab house**

Run (PowerShell):
```powershell
Compress-Archive -Path fab\gerbers\* -DestinationPath fab\medal-gerbers.zip -Force
```

- [ ] **Step 4: Commit**

```bash
git add fab/gerbers fab/medal-gerbers.zip
git commit -m "feat(fab): export gerbers + drill, zipped for fab"
```

### Task 6.2: Bill of materials

**Files:**
- Create: `bom/bom.csv`

- [ ] **Step 1: Write the BOM (verify each supplier number on lcsc.com before ordering)**

```csv
Ref,Qty,Part,Value,Footprint,Supplier,SupplierPN,UnitEUR,Notes
U1,1,ATtiny1616-SN,,SOIC-20W,LCSC,C133158,1.20,Verify PN+stock on lcsc.com
D0-D7,8,LED amber,2.0V,0805,LCSC,C72038,0.02,Amber 0805; verify Vf
R1-R8,8,Resistor,470,0805,LCSC,C17710,0.005,470 ohm 0805
C1,1,Capacitor,100nF,0805,LCSC,C49678,0.01,MLCC X7R
C2,1,Capacitor,10uF,0805,LCSC,C15850,0.03,MLCC
SW1,1,Slide switch SPDT,,SS-12D00,LCSC,C431540,0.30,Confirm footprint matches
BT1,1,CR2032 holder,,Keystone 3034,LCSC,C70379,0.30,Confirm footprint matches
J1,1,Header 1x03,,2.54mm,LCSC,C124378,0.02,Unpopulated UPDI pads
BATT,1,CR2032 cell,,,local,-,0.30,Buy locally
RING,1,Jump ring + lanyard,,,local,-,0.50,Per-rank ribbon color
```
Each `SupplierPN` is a starting candidate — open it on lcsc.com, confirm it's in stock and the footprint matches what you placed, and correct the number if needed. This is a verification action, not a guess to leave unchecked.

- [ ] **Step 2: Compute per-medal cost and add a total row**

Sum `UnitEUR × Qty` (≈€5–7/medal incl. PCB share). Add a `TOTAL` comment row.

- [ ] **Step 3: Commit**

```bash
git add bom/bom.csv
git commit -m "feat(bom): parts list with supplier numbers and per-medal cost"
```

---

## Order & Assembly (Phase 7 — physical, manual)

### Task 7.1: Place the batch order

**Files:** none (procurement)

- [ ] **Step 1: Order PCBs**

Upload `fab/medal-gerbers.zip` to JLCPCB or PCBWay. Settings: round board, **ENIG finish**, quantity 5 (minimum; yields 4 + 1 spare). Confirm the 4 mm hole and outline render correctly in their preview.

- [ ] **Step 2: Order parts**

Order all `bom/bom.csv` line items (×5 for SMD parts to allow spares) in one LCSC cart. Buy CR2032 cells and lanyards/ribbons (4 rank colors) locally.

### Task 7.2: Assemble and flash the 4 medals

**Files:**
- Modify: `firmware/medal/config.h` (set `RANK` per medal)

- [ ] **Step 1: Solder**

Hand-solder U1, R1–R8, D0–D7, C1, C2, SW1, BT1 holder, and J1 pads on each board. Inspect for bridges (especially U1's SOIC pins).

- [ ] **Step 2: Self-test each board**

Set `BLINK_TEST 1` in `config.h`, flash via SerialUPDI (UPDI/VCC/GND pads), confirm all 8 LEDs light in sequence. Set `BLINK_TEST 0` again.

- [ ] **Step 3: Flash per-rank firmware**

For each medal, set `RANK` to 1/2/3/4 in `config.h`, flash, and insert a CR2032. Confirm it plays the rank pulses + comet then sleeps.

- [ ] **Step 4: Finish**

Mount the jump ring + the rank-colored lanyard, mark the back rank box, and verify the slide switch toggles power cleanly.

- [ ] **Step 5: Final commit (record the as-built config)**

```bash
git add firmware/medal/config.h
git commit -m "chore: finalize as-built firmware config"
```

---

## Notes for the implementer

- **Firmware (Phase 1) is fully buildable and testable today** with no hardware and no KiCad — start there for fast feedback.
- **Phases 2, 7 need physical hardware** (a test ATtiny1616 + SerialUPDI adapter; then the fabbed boards). If hardware isn't on hand, complete Phases 1, 3–6 (all the design deliverables) and leave the hardware-verification steps checked-off when the parts arrive.
- The **LED pin map in the plan header is the contract** between firmware and schematic — if you change it in one place, change it in both.
