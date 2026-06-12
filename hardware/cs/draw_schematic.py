"""Draw the medal schematic as a readable one-page overview (schemdraw).

The circuit-synth output (medal/) is the connectivity source of truth, but its
auto-drawn sheet is label-based and unreadable. This redraws the same circuit
with real signal wires + standard VCC/GND power flags for documentation:
CR2032 + slide switch -> VCC, decoupling, ATtiny1616, 8x resistor+LED to GND,
UPDI pads. Pin numbers are SOIC-20 and match the firmware pin-map contract in
docs/design.md.

Run:  ..\\..\\.venv\\Scripts\\python.exe draw_schematic.py
Outputs medal-sch.svg + medal-sch.pdf next to this script.
"""
import os

import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))


def vcc(label=True):
    e = elm.Vdd().label("VCC", fontsize=9) if label else elm.Vdd()
    return e


# LED index -> (megaTinyCore pin name, SOIC-20 physical pin), LED1..LED8 = D1..D8
LED_PINS = [
    ("PA1", 17), ("PA2", 18), ("PA3", 19), ("PA4", 2),
    ("PA5", 3), ("PA6", 4), ("PA7", 5), ("PB0", 11),
]

d = schemdraw.Drawing()
d.config(unit=2.0, fontsize=10)

# --- U1: ATtiny1616 --------------------------------------------------------
n = len(LED_PINS)
pins = [
    elm.IcPin(name="VDD", pin="1", side="left", slot="3/3", anchorname="VDD"),
    elm.IcPin(name="PA0/UPDI", pin="16", side="left", slot="2/3", anchorname="UPDI"),
    elm.IcPin(name="GND", pin="20", side="left", slot="1/3", anchorname="GND"),
] + [
    elm.IcPin(name=name, pin=str(phys), side="right",
              slot=f"{n - i}/{n}", anchorname=name)
    for i, (name, phys) in enumerate(LED_PINS)
]
U1 = elm.Ic(pins=pins, w=4.2, pinspacing=1.6, edgepadH=0.6, plblsize=9)
d += U1.at((0, 0))
d += elm.Label().at((U1.center[0], U1.GND[1] - 1.5)).label(
    "U1  ATtiny1616 (SOIC-20)", fontsize=11)

# --- LED chains: pin -> 470R -> LED -> GND bus ------------------------------
bus_x = None
for i, (name, phys) in enumerate(LED_PINS):
    start = getattr(U1, name)
    d += elm.Line().at(start).right(0.6)
    d += elm.Resistor().right().label(f"R{i+1}\n470", loc="top", fontsize=9)
    led = elm.LED().right().label(f"D{i+1}", loc="bottom", fontsize=9)
    d += led
    if bus_x is None:
        bus_x = led.end[0] + 0.9
    d += elm.Line().at(led.end).tox(bus_x)
    d += elm.Dot()

top_y = getattr(U1, LED_PINS[0][0])[1]
bot_y = getattr(U1, LED_PINS[-1][0])[1]
d += elm.Line().at((bus_x, top_y)).toy(bot_y)        # GND bus down the ring
d += elm.Line().at((bus_x, bot_y)).down(0.7)
d += elm.Ground()

# anchors
v, vy = U1.VDD
uy = U1.UPDI[1]
gy = U1.GND[1]

# --- U1 power pins -> power flags -------------------------------------------
d += elm.Line().at(U1.VDD).left(1.0)
d += vcc()
d += elm.Line().at(U1.GND).left(1.0)
d += elm.Ground()

# --- Power source: CR2032 -> slide switch -> VCC (own block, far left) ------
src_x = v - 9.2
d += elm.Vdd().at((src_x, vy + 0.5))
d += elm.Switch().at((src_x, vy + 0.5)).down().label("SW1\nslide SPDT", loc="left", fontsize=9)
d += elm.BatteryCell().down().label("BT1\nCR2032\n3 V", loc="left", fontsize=9)
d += elm.Line().down(0.4)
d += elm.Ground()

# --- Decoupling caps (between source and MCU) ------------------------------
for off, ref, val in ((5.4, "C1", "100n"), (6.9, "C2", "10µ")):
    cx = v - off
    d += elm.Vdd().at((cx, vy + 0.5))
    d += elm.Capacitor().at((cx, vy + 0.5)).down(1.8).label(f"{ref}\n{val}", loc="right", fontsize=9)
    d += elm.Line().down(0.3)
    d += elm.Ground()

# --- J1: UPDI programming pads (open lower-left area) -----------------------
pad_x = v - 3.0
pad_updi = (pad_x, gy - 1.0)
pad_vcc = (pad_x, gy - 2.0)
pad_gnd = (pad_x, gy - 3.0)
# UPDI pad: pad -> up -> across to the UPDI pin
d += elm.Wire("-|").at(U1.UPDI).to(pad_updi)
d += elm.Dot(open=True).at(pad_updi).label("UPDI", loc="left", fontsize=9)
# VCC pad -> VCC flag
d += elm.Dot(open=True).at(pad_vcc).label("VCC", loc="left", fontsize=9)
d += elm.Line().at(pad_vcc).right(0.8)
d += elm.Vdd().label("VCC", fontsize=8)
# GND pad -> ground
d += elm.Dot(open=True).at(pad_gnd).label("GND", loc="left", fontsize=9)
d += elm.Line().at(pad_gnd).right(0.8)
d += elm.Ground()
d += elm.Label().at((pad_x - 0.2, gy - 3.8)).label(
    "J1  programming pads (back)", fontsize=9, halign="left")

# --- title -----------------------------------------------------------------
mid_x = (bus_x + (v - 7.0)) / 2
d += elm.Label().at((mid_x, top_y + 2.4)).label("KdG IoT Ping-Pong Medal", fontsize=15)
d += elm.Label().at((mid_x, top_y + 1.6)).label(
    "ATtiny1616 + 8-LED ring · CR2032 + slide switch · UPDI pads (J1, back)",
    fontsize=10)

d.save(os.path.join(HERE, "medal-sch.svg"))
d.save(os.path.join(HERE, "medal-sch.pdf"))
d.save(os.path.join(HERE, "medal-sch.png"), dpi=150)
print("saved medal-sch.svg / .pdf / .png")
