"""Generate JLCPCB assembly files (BOM + CPL) from the pos export + bom/bom.csv
LCSC numbers. J1 is DNP (unpopulated UPDI pads) -> excluded from both."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FAB = os.path.join(HERE, "medalv2", "fab")
POS = os.path.join(FAB, "medalv2-pos.csv")

# HYBRID assembly: JLCPCB places only the top-side SMD set. BT1/SW1/J1 are
# hand-soldered, so they are excluded entirely. LCSC numbers verified on jlcsearch.
def lcsc_for(ref):
    if ref == "U1":  return ("C145558", "ATtiny1616 SOIC-20")        # was C133158 (404)
    if ref == "C1":  return ("C49678",  "100nF 0805 X7R")           # Basic
    if ref == "C2":  return ("C15850",  "10uF 0805")                # Basic
    if ref[0] == "D": return ("C434435", "LED yellow 0805")          # was C72038 (0603)
    if ref[0] == "R": return ("C17710", "470R 0805")                # Basic
    return (None, None)

# Hand-soldered / not machine-placed -> excluded from BOM + CPL
DNP = {"J1", "BT1", "SW1"}

rows = list(csv.DictReader(open(POS, encoding="utf-8")))

# ---- BOM: group by (Comment, Footprint, LCSC) ----
groups = {}
for r in rows:
    ref = r["Ref"]
    if ref in DNP:
        continue
    lcsc, comment = lcsc_for(ref)
    if not lcsc:
        continue
    key = (comment, r["Package"], lcsc)
    groups.setdefault(key, []).append(ref)


def refkey(r):
    return (r[0], int("".join(c for c in r if c.isdigit()) or 0))


bom_path = os.path.join(FAB, "medalv2-bom-jlcpcb.csv")
with open(bom_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (comment, fp, lcsc), refs in sorted(groups.items(), key=lambda kv: refkey(sorted(kv[1], key=refkey)[0])):
        desigs = ",".join(sorted(refs, key=refkey))
        w.writerow([comment, desigs, fp, lcsc])

# ---- CPL: one row per placed part ----
cpl_path = os.path.join(FAB, "medalv2-cpl-jlcpcb.csv")
with open(cpl_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in sorted(rows, key=lambda x: refkey(x["Ref"])):
        if r["Ref"] in DNP:
            continue
        layer = "Top" if r["Side"] == "top" else "Bottom"
        w.writerow([r["Ref"], f'{float(r["PosX"]):.4f}', f'{float(r["PosY"]):.4f}',
                    layer, f'{float(r["Rot"]):.0f}'])

print("BOM ->", bom_path)
print(open(bom_path, encoding="utf-8").read())
print("CPL rows:", sum(1 for _ in open(cpl_path, encoding="utf-8")) - 1)
