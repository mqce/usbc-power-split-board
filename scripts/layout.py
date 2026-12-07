"""Parametric layout for usbc-power-split.
Board origin (100, 100). USB-C flush on the left edge.
J2 (KF301) and J3 (XH) both rot 90, plug/wire entry on the right edge.
C1: THT radial CP_Radial_D6.3mm_P2.50mm (hand-solder, DNP).

Historical Copper helper used to generate placement/zone ops.
Do not run: board height later grew from 21.5 mm for the M2 holes, then was trimmed to 24.0 mm,
C2 was removed, and C3 now sits beside J3.
D2 SS34 is back on the current board (anode 5V_SERVO, cathode 5V_ESP);
the coordinates below are the old 21.5 mm generator, not the live placement.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

W, H = 34.0, 21.5
OX, OY = 100.0, 100.0  # board origin

def P(x, y):
    return [round(x, 3), round(y, 3)]

# --- placement ---
# J1 USB-C, front flush at x=100, rot -90 (same as proven EasyEDA footprint)
parts = {
    "J1": (105.1, 110.75, 270),
    "F1": (114.4, 110.75, 0),
    "R1": (110.0, 109.50, 0),
    "R2": (110.0, 112.50, 0),
    "D3": (116.3, 102.80, 270),
    "R3": (116.3, 105.60, 90),
    "D1": (121.0, 103.20, 0),   # TVS in top strip, cathode (pad1) to the left
    "C1": (119.9, 109.30, 0),   # pad1 (+5V_SERVO) left, pad2 GND right
    "J2": (129.64, 106.50, 90), # pin1 (+5V) lower, wires to the right
    "D2": (116.0, 116.60, 90),  # pad2 (A, 5V_SERVO) up, pad1 (K, 5V_ESP) down
    "C3": (111.8, 117.30, 0),
    "J3": (129.70, 117.80, 90), # pin1 (+5V) at origin (lower), latch/front to the right
}

ops = [{"op": "unlock", "all": True}]
for r, (x, y, rot) in parts.items():
    ops.append({"op": "move", "ref": r, "x": x, "y": y, "rot": rot, "force": True})

def trk(pts, w, net, layer="F.Cu"):
    return {"op": "add_track", "points": [P(*p) for p in pts], "width": w, "layer": layer, "net": net}

def via(x, y, net, size=0.8, drill=0.4):
    return {"op": "add_via", "at": P(x, y), "net": net, "size": size, "drill": drill}

# CC pads with J1 at (105.1, 110.75) rot -90: A5=(107.574, 109.50), B5=(107.574, 112.50)
t = [
    trk([(107.574, 109.50), (109.49, 109.50)], 0.25, "CC1"),
    trk([(107.574, 112.50), (109.49, 112.50)], 0.25, "CC2"),
    # R1/R2 GND sides tied together then via'd
    trk([(110.51, 109.50), (110.90, 109.50), (110.90, 112.50), (110.51, 112.50)], 0.3, "GND"),
    # LED_A: R3 pad2 (y=105.60-0.51=105.09) to D3 pad2 (y=102.80+0.7875=103.5875)
    trk([(116.3, 105.09), (116.3, 103.588)], 0.25, "LED_A"),
    # 5V_ESP rail at y=119.4 (clears C2/C3 GND pads). C3 pad1=(110.85,117.30), C2 pad1=(121.0,117.30)
    trk([(110.85, 117.30), (110.85, 119.40), (116.0, 119.40), (116.0, 118.60)], 1.0, "5V_ESP"),
    trk([(116.0, 119.40), (121.0, 119.40), (121.0, 117.30)], 1.0, "5V_ESP"),
    trk([(121.0, 119.40), (129.70, 119.40), (129.70, 117.80)], 1.0, "5V_ESP"),
]

v = [
    via(110.90, 110.75, "GND", 0.6, 0.3),
    via(109.4, 107.4, "GND"),
    via(109.4, 114.3, "GND"),
    via(114.4, 107.8, "GND"),
    via(118.2, 106.4, "GND"),
    via(124.8, 107.2, "GND"),
    via(124.8, 111.6, "GND"),
    via(111.8, 115.4, "GND"),
    via(118.4, 115.4, "GND"),
    via(124.8, 115.6, "GND"),
    via(114.0, 120.6, "GND"),
    via(127.2, 120.8, "GND"),
]
# 5V_SERVO stitching under the trunk (avoid C1 pads at (119.9,109.3) and (122.4,109.3))
v += [via(x, 111.4, "5V_SERVO") for x in (117.4, 120.5, 123.6, 126.6)]
# a couple of 5V_ESP vias near the ESP rail
v += [via(121.0, 119.6, "5V_ESP", 0.6, 0.3), via(126.4, 118.6, "5V_ESP", 0.6, 0.3)]

# Silk: '+' only next to +5V pins (F.SilkS). No GND/- marks.
# Title in the bottom-left under USB-C.
tx = [
    {"op": "add_text", "text": "5V SPLIT v1", "at": P(106.5, 119.6), "layer": "F.SilkS", "size": 1.0, "rot": 0},
    {"op": "add_text", "text": "+", "at": P(127.4, 109.0), "layer": "F.SilkS", "size": 1.2, "rot": 0},  # J2 pin1
    {"op": "add_text", "text": "+", "at": P(127.5, 117.8), "layer": "F.SilkS", "size": 1.2, "rot": 0},  # J3 pin1
    {"op": "add_text", "text": "USB-C 5V IN", "at": P(112.0, 108.2), "layer": "B.SilkS", "size": 0.8, "rot": 0},
    {"op": "add_text", "text": "SERVO", "at": P(124.6, 104.4), "layer": "B.SilkS", "size": 0.8, "rot": 0},
    {"op": "add_text", "text": "ESP", "at": P(124.8, 113.6), "layer": "B.SilkS", "size": 0.8, "rot": 0},
]

# Collect uuids of existing gr_text so pcb_edit can delete them first
pcb = (ROOT / "kicad" / "usbc-power-split.kicad_pcb").read_text()
text_uuids = re.findall(
    r'\(gr_text\s+"[^"]+"[\s\S]*?\(uuid\s+"([0-9a-f-]+)"\)',
    pcb,
)
del_ops = [{"op": "delete", "all_tracks": True, "zone_nets": ["GND"]}]
if text_uuids:
    del_ops.append({"op": "delete", "uuids": text_uuids})

call = [
    ["pcb_setup", {"width": W, "height": H}],
    ["pcb_edit", {"render": False, "ops": del_ops + ops + t + v + tx}],
    ["pcb_pour", {"net": "GND", "pad_connection": "solid", "clearance": 0.3, "render": False}],
]
json.dump(call, open(ROOT / "scripts/ops_layout.json", "w"))

# --- power zones (single polygons, no self-intersection) ---
# VBUS_RAW: C-shape from the two USB VBUS pads (y=108.35 and 113.15, x=107.574) to F1 pin1 (x=112.26)
# Arms ~1.3-1.4 mm, band at F1.
Z = [
    {
        "net": "VBUS_RAW",
        "layer": "F.Cu",
        "name": "Z_VBUS",
        "r": [
            P(107.30, 107.70), P(108.80, 107.70), P(108.80, 107.00), P(113.10, 107.00),
            P(113.10, 114.50), P(108.80, 114.50), P(108.80, 113.80), P(107.30, 113.80),
            P(107.30, 113.00), P(111.90, 113.00), P(111.90, 108.50), P(107.30, 108.50),
        ],
    },
    {
        # 5V_SERVO trunk: F1 pin2 (~116.54) across to J2, covering C1, D1 stub, D2 anode
        "net": "5V_SERVO",
        "layer": "F.Cu",
        "name": "Z_SERVO",
        "r": [
            P(115.80, 108.70), P(126.80, 108.70), P(126.80, 107.40), P(133.20, 107.40),
            P(133.20, 114.20), P(118.40, 114.20), P(118.40, 115.20), P(115.80, 115.20),
        ],
    },
    {
        "net": "5V_SERVO",
        "layer": "B.Cu",
        "name": "Z_SERVO_B",
        "r": [116.2, 108.9, 133.2, 113.8],
    },
    {
        # modest ESP pour along the bottom rail (0.5A, keep >= 1 mm)
        "net": "5V_ESP",
        "layer": "F.Cu",
        "name": "Z_ESP",
        "r": [
            P(115.20, 117.80), P(128.80, 117.80), P(128.80, 119.40), P(115.20, 119.40),
        ],
    },
]
json.dump(Z, open(ROOT / "scripts/zones.json", "w"), indent=2)
print(f"board {W} x {H} mm, {len(parts)} parts, {len(t)} tracks, {len(v)} vias, {len(tx)} texts, {len(text_uuids)} old texts to delete")
