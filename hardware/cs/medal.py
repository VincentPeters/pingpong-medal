"""
KdG IoT Ping Pong Medal — circuit-synth definition.

Code-defined schematic for the medal: ATtiny1616 driving 8 amber LEDs (each via
its own series resistor), powered by a CR2032 through a slide switch, with a
3-pad UPDI programming header. Mirrors the design spec and the firmware<->hardware
LED pin-map contract (U1 SOIC-20 pin numbers).

Run with the project venv (UTF-8 mode, KiCad 10 on PATH):
    $env:PYTHONUTF8=1
    $env:Path += ";C:\\Users\\me\\AppData\\Local\\Programs\\KiCad\\10.0\\bin"
    .\\.venv\\Scripts\\python.exe hardware\\cs\\medal.py
"""

from circuit_synth import circuit, Component, Net

# LED index -> ATtiny1616 SOIC-20 physical pin number (the firmware contract).
# PA1=17, PA2=18, PA3=19, PA4=2, PA5=3, PA6=4, PA7=5, PB0=11.
LED_PINS = [17, 18, 19, 2, 3, 4, 5, 11]

# ATtiny1616-S SOIC-20 power/programming pins.
PIN_VDD = 1
PIN_GND = 20
PIN_UPDI = 16  # PA0 / RESET / UPDI


@circuit(name="kdg_pingpong_medal")
def medal():
    """Round 45 mm medal: ATtiny1616 + 8-LED ring, CR2032 + slide switch, UPDI pads."""
    vcc = Net("VCC")
    gnd = Net("GND")
    updi = Net("UPDI")
    batt_p = Net("BATT_P")  # battery + before the switch

    # --- MCU ---
    u1 = Component(
        symbol="MCU_Microchip_ATtiny:ATtiny1616-S",
        ref="U",
        footprint="Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm",
    )
    u1[PIN_VDD] += vcc
    u1[PIN_GND] += gnd
    u1[PIN_UPDI] += updi

    # --- Power: CR2032 holder + SPDT slide switch in series with VCC ---
    bt1 = Component(
        symbol="Device:Battery_Cell",
        ref="BT",
        value="CR2032",
        footprint="Battery:BatteryHolder_Keystone_3034_1x20mm",
    )
    sw1 = Component(
        symbol="Switch:SW_SPDT",
        ref="SW",
        value="slide",
        footprint="Button_Switch_THT:SW_E-Switch_EG1218_SPDT",
    )
    bt1["+"] += batt_p
    bt1["-"] += gnd
    sw1[1] += batt_p   # common throw side
    sw1[2] += vcc      # ON position -> powers the board
    # sw1[3] left open (OFF position)

    # --- Decoupling + bulk caps across VCC/GND ---
    c1 = Component(symbol="Device:C", ref="C", value="100nF",
                   footprint="Capacitor_SMD:C_0805_2012Metric")
    c2 = Component(symbol="Device:C", ref="C", value="10uF",
                   footprint="Capacitor_SMD:C_0805_2012Metric")
    for c in (c1, c2):
        c[1] += vcc
        c[2] += gnd

    # --- 8-LED ring, each LED driven by its own GPIO through a series resistor ---
    # GPIO -> R -> LED anode -> LED cathode -> GND (GPIO HIGH = LED on).
    for i, mcu_pin in enumerate(LED_PINS):
        drive = Net(f"LED{i}")      # U1 GPIO -> resistor
        anode = Net(f"LED{i}_A")    # resistor -> LED anode
        r = Component(symbol="Device:R", ref="R", value="470",
                      footprint="Resistor_SMD:R_0805_2012Metric")
        d = Component(symbol="Device:LED", ref="D", value="amber",
                      footprint="LED_SMD:LED_0805_2012Metric")
        u1[mcu_pin] += drive
        r[1] += drive
        r[2] += anode
        d["A"] += anode   # anode (pin 2)
        d["K"] += gnd      # cathode (pin 1)

    # --- UPDI programming header (UPDI / VCC / GND) ---
    j1 = Component(
        symbol="Connector:Conn_01x03_Pin",
        ref="J",
        value="UPDI",
        footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    )
    j1[1] += updi
    j1[2] += vcc
    j1[3] += gnd


if __name__ == "__main__":
    result = medal().generate_kicad_project(
        project_name="medal",
        generate_pcb=True,
        force_regenerate=True,
        placement_algorithm="hierarchical",
    )
    print("RESULT:", result)
