"""Nudge the few parts DRC flagged on medalv2: move C1/C2 clear of U1's body,
pull SW1 in from the board edge. Footprint moves only — run before route_v2.py."""
import os
import pcbnew

PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medalv2", "medalv2.kicad_pcb")
MOVES = {            # ref -> (x_mm, y_mm)
    "C1": (147.0, 108.5),   # below U1 body (ends ~106.4), clear of pins
    "C2": (153.0, 108.5),
    # Back side: raise the big CR2032 holder to free the bottom, then stack the
    # UPDI header and the slide switch centered (x=150) below it.
    "BT1": (150.0, 96.0),
    "J1": (147.46, 112.5),  # pin1 at 147.46 -> 3-pin body centered on x=150
    "SW1": (150.0, 118.5),
}

board = pcbnew.LoadBoard(PCB)
for f in board.GetFootprints():
    r = f.GetReference()
    if r in MOVES:
        x, y = MOVES[r]
        f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        print(f"moved {r} -> {x},{y}")
pcbnew.SaveBoard(PCB, board)
print("saved")
