# Medal finishing runbook (when the JLCPCB boards arrive)

JLCPCB assembles the **top-side SMD set** (U1 ATtiny1616, D1-D8 LEDs, R1-R8, C1, C2).
Everything else is hand-finished here. Verified before order: DRC 0/0, gerbers,
part match, LED polarity, and full circuit connectivity (firmware pin-map exact).

## 1. Order these NOW (so they arrive with the PCBs)

| Item | Qty (for 10) | What to buy | Notes |
|------|-------------|-------------|-------|
| BT1 battery holder | ~12 | **Keystone 1058** CR2032 SMD holder (DigiKey 36-1058-ND, Mouser 534-1058) | Must match footprint `BatteryHolder_Keystone_1058_1x2032` |
| SW1 slide switch | ~12 | **C&K PCM-series SPDT SMD** (e.g. PCM12SMTR) — datasheet ckswitches.com/media/1424/pcm.pdf | Must match `SW_SPDT_PCM12` land. **Verify pad layout against one board before bulk-buying.** |
| CR2032 cell | ~12 | Any CR2032 | One per medal + spares |
| J1 programming | 1 set | 1x3 2.54 mm header **or** 3x pogo pins | Pogo pins = no soldering, faster for 10 boards |
| Lanyard + jump ring | 1 per medal | Ribbon (per-rank color) + 4 mm jump ring | Through the 4 mm top hole |

**Flashing tools (one-time):**
- 3.3 V USB-to-serial adapter (CP2102 / CH340 / FT232) — **3.3 V, not 5 V**
- 1x 4.7 kΩ resistor, a few jumper wires (or the pogo jig)

## 2. When the boards arrive — per board

1. **Hand-solder** BT1 (holder) and SW1 (switch). J1: solder a header only if you
   prefer that over pogo pins for flashing.

   ![back of the medal with BT1 holder and SW1 soldered](../../../docs/screenshots/IMG_20260609_150926394.jpg)
2. **Bring-up test (before inserting the battery):** power the board from the
   adapter's 3V3 via J1 (VCC+GND) and run the wiring self-test:
   ```powershell
   firmware\flash.ps1 -Port COM3 -BurnFuses -Test
   ```
   Each LED should light in turn (D1->D8). This confirms all 8 LEDs, the MCU, and
   your solder joints in one shot. `-BurnFuses` sets the 10 MHz/BOD fuses (do it on
   each fresh chip's first flash).
3. **Flash the medal firmware** (pick the rank 1-4 for this medal):
   ```powershell
   firmware\flash.ps1 -Port COM3 -Rank 1
   ```
4. **Insert the CR2032**, slide SW1 to **ON** (board-right). The animation plays for
   ~12 s (`SHOW_MS`) then the MCU sleeps. Slide OFF / cycle the switch to replay.
5. **Attach the lanyard** through the top hole.

## 3. Wiring for flashing (SerialUPDI)
```
J1 UPDI --+----------------- adapter RX
          +--[4.7k ohm]----- adapter TX
J1 GND  ----------------- adapter GND
J1 VCC  ----------------- adapter 3V3   (battery OUT while flashing)
```

## 4. Per-medal rank
`-Rank N` (1-4) = number of victory pulses before the spin. Use distinct ranks per
place and/or distinct ribbon colors. All-identical is also fine (re-run with the
same `-Rank`).

## 5. If something's off
- **No LEDs in self-test:** reflow BT1/SW1, check the CR2032/adapter power, confirm
  SW1 is ON (board-right = VCC->BATT_P).
- **Flash fails:** confirm 3.3 V adapter, COM port, and the UPDI/4.7k wiring; battery
  removed during flashing.
- **LED order looks wrong:** unlikely — the pin map (LED0-7 = PA1..PA7,PB0) was
  verified against the board. Re-run the `-Test` self-test to confirm D1->D8 order.

## 6. Per-medal cost recap (~10 medals)
SMD assembly (JLCPCB) + bare PCB + hand-solder parts (holder/switch ~€0.60) + cell
~€0.30 + ribbon ~€0.50. See `bom/bom.csv` for the line items.
