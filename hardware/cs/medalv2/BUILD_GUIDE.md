# Medal build guide — Uno programmer (jtag2updi)

Tick each box as you go. This is the **actual** path for this project: an **Arduino Uno**
as the UPDI programmer (no USB-serial adapter), verified against the board.

**Facts already verified for this board:**
- J1 header pinout (back view, lanyard hole up), left→right: **GND · VCC · UPDI**
- Battery holder BT1: **left pad = `BATT_P` (+)**, right pad = `GND` (−)
- LEDs are 470 Ω / yellow → only ~6.4 mA at 5 V, so powering from the Uno's **5 V is safe**
- `flash.ps1` already defaults to the `jtag2updi` programmer
- **Clock = 10 MHz internal** (`flash.ps1` fuses this). Chosen over 20 MHz because the
  medal runs at 3.2 V, where the datasheet caps 20 MHz to ≥4.5 V; 10 MHz is in spec to
  2.7 V, lower power, identical animation. Flashing still happens at the Uno's 5 V.

> The commands below use **COM7** — replace it with your Uno's port. Find it with:
> `[System.IO.Ports.SerialPort]::GetPortNames()` (re-check if you replug into a different USB port)

---

## Phase A — Turn the Uno into a programmer (ONE TIME)

- [ ] Plug **only the Uno** into USB (no breadboard, no medal).
- [ ] Find its COM port: `[System.IO.Ports.SerialPort]::GetPortNames()`
- [ ] Upload the jtag2updi sketch to the Uno:
      ```powershell
      arduino-cli compile --fqbn arduino:avr:uno --upload -p COM7 firmware/jtag2updi/jtag2updi
      ```
- [ ] Leave that sketch on the Uno — it is now your programmer.

---

## Phase B — Build the breadboard jig (ONE TIME)

Parts: Uno, breadboard, one 4.7 kΩ resistor, 3× Dupont leads (female end for J1).

![wiring diagram: Uno 5V/GND/D6 through the breadboard (4.7 kΩ on UPDI) to medal J1](wiring_jig.png)

```
Uno 5V   ───────────────►  breadboard (+) rail
Uno GND  ───────────────►  breadboard (−) rail
Uno D6   ──► row α  ──[ 4.7 kΩ ]──  row β

Out to the medal's J1:
   (+) rail  ─────────►  J1 VCC
   (−) rail  ─────────►  J1 GND
   row β     ─────────►  J1 UPDI   (post-resistor side)
```

- [ ] Jumper **Uno 5V → (+) rail**.
- [ ] Jumper **Uno GND → (−) rail**.
- [ ] Jumper **Uno D6 → row α** (any empty 5-hole row).
- [ ] Plug the **4.7 kΩ** bridging **row α → row β**.
- [ ] Park 3 output leads: one in **row β** (→UPDI), one in **(+) rail** (→VCC),
      one in **(−) rail** (→GND). Free ends clip to J1 in Phase C.

---

## Phase C — Per board (repeat for each medal)

### C1. Solder the hand-soldered parts
- [ ] **BT1** coin holder — dry-fit, tin one pad, tack, then solder both pads (flux helps).
- [ ] **SW1** slide switch — flux pads, tack one pin, align square, solder the rest.
- [ ] **J1** — solder a 1×3 male header into the 3 plated holes (any orientation).

### C2. Verify power path (do at least on board #1)
- [ ] Meter **DC volts**: red on J1 **VCC**-side / BT1 **left pad**, black on **GND** → expect **≈ +3.2 V** with a cell in and switch ON.
- [ ] (Optional) Confirm polarity: left BT1 pad must read **+**. (Verified left = `BATT_P`.)

### C3. Connect the jig to J1
Match J1 labels (back view, hole up): **GND · VCC · UPDI**
- [ ] J1 **GND** → (−) rail lead
- [ ] J1 **VCC** → (+) rail lead
- [ ] J1 **UPDI** → row β lead (after the 4.7 kΩ)
- [ ] **⚠️ Remove the CR2032** — the Uno's 5 V powers the board while flashing.

### C4. Burn + self-test
- [ ] First flash on a fresh chip — burns fuses **and** runs the LED self-test:
      ```powershell
      firmware\flash.ps1 -Port COM7 -BurnFuses -Test
      ```
- [ ] Watch the **front**: LEDs march **D1 → D8** in order, looping.
      (Proves MCU + all 8 LEDs + polarity + solder joints in one shot.)

### C5. Flash the real firmware
- [ ] Pick this medal's rank (1–4) and flash:
      ```powershell
      firmware\flash.ps1 -Port COM7 -Rank 1
      ```
      *(On boards 2–10, drop `-BurnFuses` — only a chip's first flash needs it.)*

### C6. Finish
- [ ] Unplug the jig.
- [ ] Insert the **CR2032 (+ up)**, slide **SW1 ON** → animation plays ~12 s then sleeps.
      Cycle the switch to replay.
- [ ] Attach **lanyard** through the top hole. ✅ Board done.

---

## Rank reference
`-Rank N` = number of victory pulses before the spin. Use distinct ranks/ribbon
colors per place, or keep them all the same — your call.

| Rank | Ribbon (suggested) |
|------|--------------------|
| 1    | (fill in)          |
| 2    | (fill in)          |
| 3    | (fill in)          |
| 4    | (fill in)          |

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Flash fails / "programmer not responding" | Re-run once (Uno auto-reset can drop the first try). If it persists, add a **10 µF cap between Uno RESET and GND** and retry. |
| No LED march in self-test | Reflow the dead LED / MCU pins; check jig VCC/GND/UPDI map to the right J1 pads; confirm 5 V on the (+) rail. |
| Wrong/!missing COM port | Re-run `[System.IO.Ports.SerialPort]::GetPortNames()`; replug the Uno. |
| LED order looks wrong | Unlikely — pin map (LED0–7 = PA1..PA7, PB0) is verified. Re-run `-Test`. |
