"""Re-route + re-pour medalv2 IN PLACE, preserving the user's hand-edited placement.

Strips stale tracks/vias/zones (footprint positions are never touched), re-routes
from the current placement via Freerouting, then fills GND pours. One session so
BuildConnectivity() keeps the imported tracks. Run with KiCad python.
"""
import math
import os
import subprocess
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "medalv2")
PCB = os.path.join(PROJ, "medalv2.kicad_pcb")
DSN = os.path.join(PROJ, "medalv2.dsn")
SES = os.path.join(PROJ, "medalv2.ses")
JAVA = r"C:\Program Files\Eclipse Adoptium\jre-25.0.3.9-hotspot\bin\java.exe"
JAR = os.path.join(HERE, "..", "..", ".tools", "freerouting-2.2.4.jar")
CX, CY, R = 150.0, 100.0, 21.9


def main():
    board = pcbnew.LoadBoard(PCB)

    # 1. rip up old routing — keep footprints (placement), edge cuts, everything else
    # RemoveNative avoids the thisown ownership-transfer bug in Remove() on KiCad 10
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    while board.GetAreaCount() > 0:
        board.RemoveNative(board.GetArea(0))
    pcbnew.SaveBoard(PCB, board)
    print("stripped routing; footprints preserved")

    # 2. export DSN from the placement and route it
    pcbnew.ExportSpecctraDSN(board, DSN)
    print("DSN exported; running Freerouting...")
    subprocess.run([JAVA, "-jar", JAR, "-de", DSN, "-do", SES, "-mp", "30"],
                   check=True, capture_output=True, text=True)
    print("Freerouting done")

    # 3. apply routes + pour GND in one session
    board = pcbnew.LoadBoard(PCB)
    pcbnew.ImportSpecctraSES(board, SES)
    n_tracks = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T)

    # SES import can re-create GND zones; strip them so we end with exactly our 2 pours
    while board.GetAreaCount() > 0:
        board.RemoveNative(board.GetArea(0))

    gnd = board.FindNet("GND")
    ring = [(CX + R * math.cos(2 * math.pi * k / 72), CY + R * math.sin(2 * math.pi * k / 72))
            for k in range(72)]
    zones = []
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNetCode(gnd.GetNetCode())
        poly = z.Outline()
        poly.NewOutline()
        for (x, y) in ring:
            poly.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
        board.Add(z)
        zones.append(z)
    board.BuildConnectivity()
    pcbnew.ZONE_FILLER(board).Fill(zones)
    pcbnew.SaveBoard(PCB, board)

    b2 = pcbnew.LoadBoard(PCB)
    tr = sum(1 for t in b2.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T)
    vi = sum(1 for t in b2.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    print(f"routed: {tr} tracks, {vi} vias, {len(list(b2.Zones()))} GND zones")


if __name__ == "__main__":
    main()
