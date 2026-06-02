"""
Generate the medal PCB from the VERIFIED circuit-synth netlist, headlessly,
via the KiCad pcbnew Python API. Bypasses the buggy drawn schematic — the .net
is the connectivity source of truth.

Places: ATtiny1616 at center, 8 LEDs on a 17 mm ring (rotated so none sits on the
top lanyard hole), each resistor just inside its LED, caps by the MCU, the CR2032
holder + slide switch + UPDI header around the lower rim. Draws a 45 mm round
Edge.Cuts outline + a 4 mm lanyard hole. Net assignment comes straight from the
netlist so the ratsnest/router knows every connection.

Run with KiCad's bundled python (has pcbnew):
    & "C:/Users/me/AppData/Local/Programs/KiCad/10.0/bin/python.exe" hardware/cs/layout.py
"""
import math
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
NET = os.path.join(HERE, "medal", "kdg_pingpong_medal.net")
OUT = os.path.join(HERE, "medal", "kdg_pingpong_medal.kicad_pcb")
FP_BASE = os.environ.get(
    "KICAD_FP_BASE",
    r"C:\Users\me\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints",
)

# Footprint overrides for parts whose netlist footprint isn't in KiCad 10 stock libs.
FP_OVERRIDE = {
    "SW1": "Button_Switch_SMD:SW_SPDT_PCM12",
    "BT1": "Battery:BatteryHolder_Keystone_1058_1x2032",
}

CX, CY = 150.0, 100.0          # board center (mm)
R_OUTLINE = 22.5               # 45 mm diameter
R_LED = 17.0
R_RES = 11.5
HOLE_Y = CY - R_OUTLINE + 3.5  # lanyard hole center
RING_START_DEG = -67.5         # rotated so the top gap clears the hole
LED_ORDER = ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"]


def mm(v):
    return pcbnew.FromMM(v)


def vec(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def parse_netlist(path):
    """Return (components: {ref: footprint_id}, nets: {netname: [(ref, pin), ...]})."""
    txt = open(path, encoding="utf-8").read()
    comps = {}
    for m in re.finditer(r'\(comp \(ref "([^"]+)"\).*?\(footprint "([^"]+)"\)', txt, re.S):
        comps[m.group(1)] = m.group(2)
    nets = {}
    # Each net block: (net (code "N") (name "NAME") (node (ref "R1") (pin "2") ...) ...)
    for nm in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)\)\s*(?=\(net |\)\)\Z|\)\s*\)\s*\Z)', txt, re.S):
        name = nm.group(1)
        nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', nm.group(2))
        nets[name] = nodes
    return comps, nets


def placement():
    """ref -> (x, y, layer_back?) in mm."""
    pos = {}
    pos["U1"] = (CX, CY, False)
    for i, ref in enumerate(LED_ORDER):
        ang = math.radians(RING_START_DEG + i * 45.0)
        pos[ref] = (CX + R_LED * math.cos(ang), CY + R_LED * math.sin(ang), False)
        ri = f"R{i + 1}"
        pos[ri] = (CX + R_RES * math.cos(ang), CY + R_RES * math.sin(ang), False)
    pos["C1"] = (CX - 4.0, CY + 5.5, False)
    pos["C2"] = (CX + 4.0, CY + 5.5, False)
    # Back side: big CR2032 holder centered (opposite layer from the MCU),
    # switch + UPDI header out at opposite lower-rim spots, clear of the holder body.
    pos["BT1"] = (CX, CY, True)
    pos["SW1"] = (CX - 13.0, CY + 13.0, True)
    pos["J1"] = (CX + 13.0, CY + 13.0, True)
    return pos


def load_fp(fpid):
    lib, name = fpid.split(":", 1)
    return pcbnew.FootprintLoad(os.path.join(FP_BASE, lib + ".pretty"), name)


def main():
    comps, nets = parse_netlist(NET)
    print(f"Parsed {len(comps)} components, {len(nets)} nets")

    board = pcbnew.CreateEmptyBoard()
    pos = placement()

    # Net objects
    netobj = {}
    for name in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netobj[name] = n

    # pad net lookup: (ref, pinnumber) -> netname
    pad_net = {}
    for name, nodes in nets.items():
        for ref, pin in nodes:
            pad_net[(ref, pin)] = name

    placed = 0
    for ref, fpid in comps.items():
        fpid = FP_OVERRIDE.get(ref, fpid)
        fp = load_fp(fpid)
        if fp is None:
            print(f"  !! footprint not found for {ref}: {fpid}")
            continue
        fp.SetReference(ref)
        x, y, back = pos.get(ref, (CX, CY + 25, False))
        fp.SetPosition(vec(x, y))
        board.Add(fp)
        if back:
            fp.Flip(fp.GetPosition(), False)
        # assign nets to pads
        for pad in fp.Pads():
            key = (ref, pad.GetNumber())
            if key in pad_net:
                pad.SetNet(netobj[pad_net[key]])
        placed += 1
    print(f"Placed {placed} footprints")

    # Round board outline on Edge.Cuts (MUST exist before filling zones — the
    # zone filler clips the pour to the board edge).
    circ = pcbnew.PCB_SHAPE(board)
    circ.SetShape(pcbnew.SHAPE_T_CIRCLE)
    circ.SetLayer(pcbnew.Edge_Cuts)
    circ.SetCenter(vec(CX, CY))
    circ.SetEnd(vec(CX + R_OUTLINE, CY))
    circ.SetWidth(mm(0.15))
    board.Add(circ)

    # 4 mm lanyard hole (inner Edge.Cuts circle)
    hole = pcbnew.PCB_SHAPE(board)
    hole.SetShape(pcbnew.SHAPE_T_CIRCLE)
    hole.SetLayer(pcbnew.Edge_Cuts)
    hole.SetCenter(vec(CX, HOLE_Y))
    hole.SetEnd(vec(CX + 2.0, HOLE_Y))
    hole.SetWidth(mm(0.15))
    board.Add(hole)

    # GND pours are added in a second pass (add_pours.py) on the saved board —
    # filling a zone on a CreateEmptyBoard() in-memory board segfaults; on a
    # loaded board it's stable.
    pcbnew.SaveBoard(OUT, board)
    print(f"Saved {OUT}")
    print(f"pcbnew {pcbnew.Version()}")


if __name__ == "__main__":
    main()
