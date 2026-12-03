# usbc-power-split (5V split, USB-C -> servo + ESP32-S3)

Upstream of the ws2 half-duplex servo adapter (its J4 = KF301-5.0-2P C474881).
Board 41.5 x 24.5 mm, 2 layers, 1.6 mm, no mounting holes.

Chain: USB-C (J1, CC1/CC2 5.1k each) -> F1 PTC 3A hold (1812) -> 5V_SERVO node
  - D1 SMAJ5.0A TVS (5V_SERVO -> GND)
  - C1 470uF/10V -> J2 KF301-5.0-2P: pin1 = +5V, pin2 = GND   (servo)
  - R3 1k + D3 LED (power indicator)
  - D2 SS34 (anode 5V_SERVO, cathode 5V_ESP) -> C2 100uF/16V + C3 10uF
      -> J3 JST XH 2P: pin1 = +5V, pin2 = GND                  (ESP32-S3)
5V only (no PD). Load: 4 servos, max 2 moving, ~2.1 A servo + 0.5 A ESP worst case.

Files: intended_netlist.json (written first), verify/ (ERC, DRC, netlist compare, widths),
images/, copper-out/fab/ (gerbers, BOM, CPL), scripts/layout.py (parametric placement + routing).
