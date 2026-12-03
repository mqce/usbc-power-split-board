# usbc-power-split (5V split, USB-C -> servo + ESP32-S3)

Upstream of the ws2 half-duplex servo adapter (its J4 = KF301-5.0-2P C474881).
Board 34.0 x 21.5 mm, 2 layers, 1.6 mm, no mounting holes.
USB-C is SHOU HAN TYPE-C 6P (C456012, JLC Extended, 3A, EasyEDA footprint):
VBUS A9/B9, GND A12/B12, CC1 A5, CC2 B5, shell legs pin 7. Front flush with
the left board edge. J2 and J3 both face the right edge (wire/plug entry on
the same side), pin 1 = +5V, pin 2 = GND, silk '+' only next to the +5V pin.

Chain: USB-C (J1, CC1/CC2 5.1k each) -> F1 PTC 3A hold (1812) -> 5V_SERVO node
  - D1 SMAJ5.0A TVS (5V_SERVO -> GND)
  - C1 470uF/10V THT radial CP_Radial_D6.3mm_P2.50mm (DNP, hand-solder) -> J2
  - R3 10k + D3 LED (dim power indicator)
  - D2 SS34 (anode 5V_SERVO, cathode 5V_ESP) -> C2 100uF/16V THT radial
      (same D6.3 P2.50 footprint, DNP, hand-solder; a 470uF 10V 6.3mm also fits)
      + C3 10uF 0805 SMD -> J3 JST XH 2P
5V only (no PD). Load: 4 servos, max 2 moving, ~2.1 A servo + 0.5 A ESP worst case.

C1 and C2 are marked DNP / excluded from the JLCPCB BOM and CPL; they stay in
the schematic and netlist. Hisashi will hand-solder them later. J1 is assembled.

Files: intended_netlist.json, verify/, images/, copper-out/fab/, scripts/layout.py.
