# USB-C 5V 電源分岐基板

USB-C から 5 V を取り、サーボ用（KF301）と ESP32-S3 用（JST XH 2P）に分配する基板です。半二重サーボ基板の上流に置きます。サイズは 34.0 × 24.3 mm。左側の角 2 か所に M2 穴があります。

続きの作業、レビューへの回答、まだ入れていない修正案は [HANDOFF.md](HANDOFF.md) を見てください。根拠付きの詳細は [review_response_v1.md](review_response_v1.md)、回路メモは [SPEC.md](SPEC.md) にあります。

KiCad 10 で `usbc-power-split.kicad_pro` を開いてください。USB-C（EasyEDA）と KF301 のライブラリは `libs/` に同梱しています。発注用一式は `fab-final/usbc-power-split-JLCPCB-all.zip` です。C1/C2（電解）は DNP で、後から手ハンダする穴だけ開けてあります。

**運用上の注意（基板には未シルク）:** 5 V/3 A（15 W）以上の USB-C 充電器専用です。PC のポートや USB-A→C ケーブルは使わないでください。
