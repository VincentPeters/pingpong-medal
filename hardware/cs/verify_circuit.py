"""Dump pad->net for every component to verify the medal circuit functionally."""
import os, pcbnew
PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medalv2", "medalv2.kicad_pcb")
b = pcbnew.LoadBoard(PCB)

refs = ["U1", "SW1", "J1", "BT1", "C1", "C2"] + [f"R{i}" for i in range(1, 9)] + [f"D{i}" for i in range(1, 9)]
padnet = {}
for ref in refs:
    fp = b.FindFootprintByReference(ref)
    if not fp:
        print("MISSING", ref); continue
    for pad in fp.Pads():
        padnet[(ref, pad.GetNumber())] = pad.GetNetname()

print("== U1 (ATtiny1616 SOIC-20) pin -> net ==")
for n in range(1, 21):
    print(f"  pin {n:2}: {padnet.get(('U1', str(n)), '?')}")

print("\n== LED chains (R pins / D pins) ==")
for i in range(1, 9):
    r = f"R{i}"; d = f"D{i}"
    print(f"  {r}: 1={padnet.get((r,'1'),'?'):10} 2={padnet.get((r,'2'),'?'):10} | "
          f"{d}: 1={padnet.get((d,'1'),'?'):10} 2={padnet.get((d,'2'),'?'):10}")

print("\n== Power / switch / header ==")
for ref in ["C1", "C2", "SW1", "J1", "BT1"]:
    fp = b.FindFootprintByReference(ref)
    pins = " ".join(f"{p.GetNumber()}={p.GetNetname() or '-'}" for p in fp.Pads())
    print(f"  {ref}: {pins}")

# net -> pins (for key nets)
print("\n== Net membership ==")
nets = {}
for (ref, pn), net in padnet.items():
    nets.setdefault(net, []).append(f"{ref}.{pn}")
for net in ["VCC", "GND", "BATT_P", "UPDI"] + [f"LED{i}_A" for i in range(8)]:
    if net in nets:
        print(f"  {net}: {', '.join(sorted(nets[net]))}")
# also show any nets matching LED
for net in sorted(nets):
    if net.startswith("LED") and net not in [f"LED{i}_A" for i in range(8)]:
        print(f"  {net}: {', '.join(sorted(nets[net]))}")
