# usbc-power-split (5V split, USB-C -> servo + ESP32-S3)

Upstream of the ws2 half-duplex servo adapter (its J4 = KF301-5.0-2P C474881).
Board 34.0 x 24.0 mm, 2 layers, 1.6 mm. Two NPTH M2 mounting holes (H1/H2, MountingHole_2.2mm_M2, 2.2 mm drill, 4.4 mm copper keepout, 4.9 mm courtyard) at the left corners only: H1 (103.00, 101.60), H2 (103.00, 119.90) in KiCad mm (origin of the board is (100, 98.75)). Hole centers are 3.00 mm from the left edge and 2.85 mm from the top and bottom edges, and 4.03 mm from the J1 USB-C courtyard (4.63–4.68 mm from the J1 fab body). Excluded from BOM and CPL. Height was 24.3 mm so the holes sat 3.00 mm from the top and bottom; it is now 24.0 mm. A 5 mm washer (radius 2.5 mm) still stays on the board, with 0.35 mm of board outside the washer. The hole stays ≥3.5 mm from J1.
USB-C is SHOU HAN TYPE-C 6P (C456012, JLC Extended, 3A, EasyEDA footprint):
VBUS A9/B9, GND A12/B12, CC1 A5, CC2 B5, shell legs pin 7. Front flush with
the left board edge. J2 and J3 both face the right edge (wire/plug entry on
the same side), pin 1 = +5V, pin 2 = GND. Front silk has '+' beside pin 1 and
'-' beside pin 2, plus motor(2A) / mcu(0.5A) / DC IN(ALT). There is no back silk. D1 is unidirectional SMAJ5.0A
(symbol copper-lcsc:SMAJ5.0A_C19077523): pad 1 = cathode = 5V_SERVO, pad 2 = anode = GND,
footprint Diode_SMD:D_SMA. GND / 5V_SERVO zones use thermal reliefs (spoke 0.6 mm);
Z_VBUS stays solid on the USB-C SMD pads.

Chain: USB-C (J1, CC1/CC2 5.1k each) or spare J4 (pin 1 = +, pin 2 = GND, 1.0 mm PTH, 2.54 mm pitch, not in BOM/CPL) -> VBUS_RAW -> F1 PTC 3.5A hold (1812L350/16GR, C7542974) -> 5V_SERVO node
  - D1 SMAJ5.0A unidirectional TVS (cathode on 5V_SERVO, anode on GND)
  - C1 47uF ≥16V THT radial CP_Radial_D6.3mm_P2.50mm (DNP, hand-solder; recommended LCSC C45100 = 47uF 50V D6.3 P2.5) -> J2
  - R3 10k + D3 LED (dim power indicator)
  - D2 SS34 (MDD, LCSC C8678, JLC Basic, SMA): anode on 5V_SERVO, cathode on 5V_ESP
  - C3 10uF 0805 beside J3 pin 1, both on 5V_ESP (JST XH 2P)
    (no second electrolytic)
5V only (no PD). Load: 4 servos, max 2 moving, ~2.1 A servo + 0.5 A ESP worst case.

Operational rule: power the ESP from J3 only — do not also plug the ESP board USB
(or any other 5V source) while J3 is connected. J4 is an alternate input on VBUS_RAW
(same PTC and TVS as USB). Do not connect USB and J4 at the same time.

C1 is marked DNP / excluded from the JLCPCB BOM and CPL; it stays in the
schematic and netlist for hand-solder later. J1 is assembled.
C2 (100uF) was removed: it did not isolate the ESP rail and only added hot-plug
charge. Isolation is D2. C3 sits on 5V_ESP, next to J3.

v1 capacitor decision (DNP / hand-solder), revised 2026-12-06:
- The servo adapter carries the servo-rail bulk (220 µF / 16 V) and SMAJ9.0A. This board is the dedicated 5 V feed for that adapter.
- C1 is the local servo-rail capacitor only: **47 µF / ≥16 V** in the existing 6.3 mm / 2.5 mm holes. Recommended part: CX KS476M050E07RR0VH2FP0 (LCSC C45100, 47 µF 50 V). Do not fit 470 µF — that stacks with the servo board's 220 µF on USB plug-in. The ESP rail after D2 is C3 (10 µF) only.
- Footprint unchanged (`Capacitor_THT:CP_Radial_D6.3mm_P2.50mm`).
- Do not add another electrolytic on 5V_SERVO.

Files: kicad/ (project + libs), images/, fab/, intended_netlist.json, verify/, scripts/layout.py.
