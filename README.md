# USB-C 5V 電源分岐基板

USB-C から 5 V を取り、サーボ用（KF301）と ESP32-S3 用（JST XH 2P）に分配する基板です。

KiCad 10 で `usbc-power-split.kicad_pro` を開いてください。USB-C（EasyEDA）と KF301 のライブラリは `libs/` に同梱しています。発注用一式は `fab-final/usbc-power-split-JLCPCB-all.zip` です。

## 仕様

| 項目 | 内容 |
|---|---|
| 基板サイズ | 34.0 × 24.3 mm、2 層、1.6 mm、1 oz 想定 |
| 実装穴 | 左側の角 2 か所のみ（H1/H2、M2、ドリル 2.2 mm NPTH）。BOM/CPL 対象外 |
| 入力 | USB-C 6 ピン電源専用（C456012）。CC1/CC2 に 5.1 kΩ。5 V のみ（PD なし） |
| サーボ出力 | J2 KF301-5.0-2P。ピン1 = +5V、ピン2 = GND。シルク「+」のみ。右辺向き |
| ESP 出力 | J3 JST XH 2P（B2B-XH-A）。ピン1 = +5V、ピン2 = GND。シルク「+」のみ。右辺向き |
| 負荷想定 | サーボ 4 個、同時駆動最大 2 個。最悪でもサーボ約 2.1 A ＋ ESP 約 0.5 A |

電源経路:

```
USB-C (J1, CC 5.1k) → F1 PTC（保持 3.5 A, 1812L350/16GR）→ 5V_SERVO
  ├─ D1 SMAJ5.0A（TVS）
  ├─ C1 470 µF/10 V THT（DNP）→ J2
  ├─ R3 10 kΩ + D3 赤 LED
  └─ C2 100 µF/16 V THT（DNP）+ C3 10 µF → J3（SS34 なし・直結）
```

- C3 は ESP 分岐側（入力側ではない）。入力への 10 µF MLCC 追加は非推奨。
- C1/C2（電解）は DNP で、後から手ハンダする穴だけ開けてあります。

## 運用上の注意

- **5 V/3 A（15 W）以上の USB-C 充電器専用**です。PC のポートや USB-A→C ケーブルは使わないでください。
- **ESP への給電は、この基板の J3 のみ**にしてください。ESP ボードの USB（や別の 5 V 入力）と J3 を同時に使わないでください。サーボ側と ESP 側はダイオード無しの直結なので、同時給電すると電源どうしがぶつかり、逆流します。
- 実機未検証です。最悪電流（約 2.6 A）に対し、3 A ソース／コネクタ定格の余裕は薄いです。

## 部品表（JLCPCB）

| Ref | 部品 | LCSC | 区分 | 備考 |
|---|---|---|---|---|
| J1 | TYPE-C 6P | C456012 | Extended | CPL 270°。EasyEDA FP 同梱 |
| F1 | 1812L350/16GR | C7542974 | Extended | PTC 3.5 A hold |
| D1 | SMAJ5.0A | C19077523 | Preferred | TVS |
| D3 | 赤 LED 0603 | C2286 | Basic | |
| C1 | 470 µF/10 V ラジアル | — | DNP | 手ハンダ。BOM/CPL 外 |
| C2 | 100 µF/16 V ラジアル | — | DNP | 同上。φ6.3 なら増量可 |
| C3 | 10 µF 0805 | C15850 | Basic | ESP 側 |
| R1, R2 | 5.1 kΩ 0402 | C25905 | Basic | CC Rd |
| R3 | 10 kΩ 0402 | C25744 | Basic | LED 直列 |
| J2 | KF301-5.0-2P | C474881 | Extended（THT） | サーボ |
| J3 | B2B-XH-A | C158012 | Extended（THT） | ESP |
| H1, H2 | M2 穴 | — | 非実装 | NPTH |

製造データは `fab-final/`（ガーバー zip、BOM、CPL、一式 zip）です。

## 未着手・要判断

| 順 | 内容 | 備考 |
|---|---|---|
| 1 | ホットプラグ波形を実測 | VBUS / サーボ 5V / ESP 5V、充電器を数種 |
| 2 | C2 増量の要否 | 実測後。220 µF/16 V または 470 µF/10 V（DNP・同一 FP） |
| 3 | C1 を 16 V 品へ | 手ハンダ時の選択肢（容量は 220–330 µF） |
| 4 | 6 ピン USB-C データシートの 3 A 定格照合 | C456012 |
| 5 | JLC 実装プレビューで CPL 極性確認 | 下記手順 |
| v2 | CC を ESP ADC で読む | J3 の 4 ピン化など。3 A 検出時のみサーボ許可 |
| v2 | サーボ側ソフトスタート | P-MOS + RC |

任意・低優先: VBUS 腕（約 0.95 mm×2）の拡幅、残シルク警告（J1 端クリップ等）。

非推奨: 入力 10 µF MLCC、LM66100 置換、F1 保持電流の引き下げ。

## JLC 実装向き（CPL）確認

`fab-final/usbc-power-split-CPL-JLCPCB.csv` は KiCad 座標のままです。発注前にプレビューで確認してください。

| Ref | Rotation | 確認ポイント |
|---|---|---|
| J1 | 270° | 開口が基板左端外向き |
| D1 | 0° | カソード帯が 5V_SERVO（pin1）側 |
| D3 | 270° | カソードが GND（pin1）側 |
| F1 | 0° | パッド位置が BOM と一致 |

手順: jlcpcb.com/quote → PCB Assembly → BOM/CPL アップロード → 向きプレビュー → 支払前に目視。

## ローカルでのチェック方法

KiCad 10.0.8 の `kicad-cli` を PATH に入れ、リポジトリ根で実行します（このマシンでは `%LOCALAPPDATA%\Programs\KiCad\10.0\bin`）。

```bash
kicad-cli sch erc --format json -o verify/erc.json usbc-power-split.kicad_sch
kicad-cli pcb drc --format json --schematic-parity --refill-zones --severity-all \
  -o verify/drc.json usbc-power-split.kicad_pcb
kicad-cli sch export netlist --format kicadsexpr -o verify/netlist.net usbc-power-split.kicad_sch
python3 verify/compare_netlist.py verify/netlist.net
```

`--refill-zones` だけでは基板ファイルは上書きされません。ゾーンを書き戻すときだけ `--save-board` を付けてください。

## 開発メモ

- `scripts/layout.py` は履歴用です。高さ 21.5 mm 前提のため、現行 24.3 mm 基板へそのまま再実行しないでください。
- ライブラリは `${KIPRJMOD}/libs/...` です。標準部品・3D には KiCad 10 公式ライブラリが必要です。
- リポジトリに含む: KiCad ソース、`libs/`、`fab-final/`、`images/`、`intended_netlist.json`、`verify/`、`scripts/layout.py`、`SPEC.md`、`review_response_v1.md`、本 README。
- 含まない: `.copper/`、`copper-out/`、`log.jsonl`、`*.lck`、`*.kicad_prl`。
