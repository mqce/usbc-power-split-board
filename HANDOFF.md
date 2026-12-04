# 引き継ぎメモ: USB-C 5V 電源分岐基板

ローカル Cursor で続きの作業をするための引き継ぎです。レビュー回答（`review_response_v1.md`）時点では基板は未修正です。提案の回路変更はまだ入れていません。

## 目的・仕様

USB-C から 5 V を取り、サーボ用と ESP32-S3 用に分配する基板です。半二重サーボ基板（`feetech-halfduplex-servo-board`）の手前（上流）に置きます。サーボ側出力 J2 を、そちら基板の J4（同じ KF301）へつなぐ想定です。

| 項目 | 内容 |
|---|---|
| 基板サイズ | 34.0 × 24.3 mm、2 層、1.6 mm、1 oz 想定 |
| 実装穴 | 左側の角 2 か所のみ（H1/H2、M2、ドリル 2.2 mm NPTH）。BOM/CPL 対象外。穴中心は端から 3.00 mm、USB-C 本体まで約 4.6 mm（courtyard まで約 4.03 mm）。5 mm ワッシャーを載せるため、穴追加時に高さを 21.5 mm から 24.3 mm へ広げた |
| 入力 | USB-C 6 ピン電源専用（SHOU HAN TYPE-C 6P、C456012、定格 3 A）。CC1/CC2 に 5.1 kΩ 各 1 本。5 V のみ（PD なし） |
| サーボ出力 | J2 KF301-5.0-2P。ピン1 = +5V、ピン2 = GND。シルクは「+」のみ。右辺向き |
| ESP 出力 | J3 JST XH 2P（B2B-XH-A）。ピン1 = +5V、ピン2 = GND。シルクは「+」のみ。J2 と同じ右辺向き |
| 負荷想定 | サーボ 4 個、同時駆動は最大 2 個、荷重約 100 g。最悪でもサーボ約 2.1 A ＋ ESP 約 0.5 A 程度を想定 |

電源経路:

```
USB-C (J1, CC 5.1k) → F1 PTC（保持 3 A）→ 5V_SERVO
  ├─ D1 SMAJ5.0A（TVS、5V_SERVO–GND）
  ├─ C1 470 µF/10 V THT（DNP、後から手ハンダ）→ J2
  ├─ R3 10 kΩ + D3 赤 LED（約 0.3 mA、暗め）
  └─ D2 SS34（逆流防止）→ C2 100 µF/16 V THT（DNP）+ C3 10 µF 0805 → J3
```

**C3 の位置に注意:** レビュー指示書では「入力側 10 µF」と書かれていますが、実装は ESP 側（D2 の後段）です。USB 入力側にはコンデンサを置いていません（ホットプラグ時のセラミックによるリンギングを避けるため、入力への 10 µF MLCC 追加は非推奨）。

ESP 側は SS34 の降下で約 4.4–4.6 V になります。ESP ボード上のレギュレータで 3.3 V を作る構成です。

## 部品表（JLCPCB）

| Ref | 部品 | LCSC | 区分 | 備考 |
|---|---|---|---|---|
| J1 | TYPE-C 6P（C456012） | C456012 | Extended | 3 A。EasyEDA フットプリント `TYPE-C-SMD_TYPE-C-6P_1`。CPL 回転 270°。JLC 実装対象（手ハンダしたい場合は BOM/CPL から外せる） |
| F1 | 1812L300/16GR | C18198349 | Extended | PTC、保持 3 A / トリップ 5 A。交換候補は下記 TODO |
| D1 | SMAJ5.0A | C19077523 | Preferred | 入力サージ保護用 TVS |
| D2 | SS34 | C8678 | Basic 相当 | サーボ→ESP の逆流防止。逆接保護ではない |
| D3 | 赤 LED 0603 | C2286 | Basic | 電源表示 |
| C1 | 470 µF/10 V ラジアル | — | DNP | THT `CP_Radial_D6.3mm_P2.50mm`。後から手ハンダ。BOM/CPL 対象外 |
| C2 | 100 µF/16 V ラジアル | — | DNP | 同じフットプリント。470 µF/10 V（φ6.3）も入る。BOM/CPL 対象外 |
| C3 | 10 µF 0805 | C15850 | Basic | **ESP 側**（入力側ではない） |
| R1, R2 | 5.1 kΩ 0402 | C25905 | Basic | CC1 / CC2 の Rd |
| R3 | 10 kΩ 0402 | C25744 | Basic | LED 直列（暗い目安で 1 kΩ から変更） |
| J2 | KF301-5.0-2P | C474881 | Extended（THT） | サーボ出力 |
| J3 | B2B-XH-A | C158012 | Extended（THT） | ESP 出力 |
| H1, H2 | M2 穴 | — | 非実装 | NPTH、BOM/CPL 対象外 |

Extended 費用は現状 J1 と F1（SMT）が主で、J2/J3 は THT 手付け工賃側です。Copper の見積は THT を含めて多めに出すことがあります。

製造データは `fab-final/` にあります（M2 穴追加後の基板から出力した一式）。

- `usbc-power-split-JLCPCB.zip` … ガーバー
- `usbc-power-split-BOM-JLCPCB.csv` / `...-CPL-JLCPCB.csv`
- `usbc-power-split-JLCPCB-all.zip` … 発注用一式

CPL で J1 は 270°。発注前に JLC の実装プレビューで向きを確認してください。6 ピン USB-C のデータシート上の定格は、手元では未照合です。

## 設計判断と理由

- USB-C は当初 16 ピンだったが手ハンダが難しいため、6 ピン電源専用（C456012）に変更した。VBUS/GND/CC とシェル脚のみ。
- CC は 5.1 kΩ の Rd のみ。CC 電圧を読む回路はない（規格上は 3 A を「認識した Sink」にはならない。運用で 5 V/3 A 充電器専用とする案）。
- サーボと ESP の分岐はヒューズ直後。サーボ大電流が ESP 側の銅を通らない。GND は USB 付近で合流するスターに近い形。
- C1/C2 は電解の DC バイアス耐性とホットプラグ過電圧を考えて THT 電解とし、手ハンダ用の穴だけ開けてある（DNP）。
- 入力近くに大容量セラミックを置かない（USB-C ホットプラグのリンギング）。
- 電源 LED は明るさ控えめで、直列 10 kΩ（約 0.3 mA）。
- 出力 2 系統は同じ向き、シルクは「+」のみ。
- M2 穴は左側 2 か所のみ。コネクタとの間隔を確保するため基板を高くした。太めの USB-C プラグ（幅約 14 mm）だと 5 mm ワッシャーにわずかに当たる可能性あり。頭径約 4 mm のネジならほぼ当たらない想定。

銅幅の目安（実測）: VBUS 腕 約 0.95 mm、5V_SERVO は両層合計で十分広い（最小でも数 mm ＋裏面バー）、5V_ESP 約 1.8–2.2 mm。詳細は `verify/widths.txt` と `review_response_v1.md`。

## 現状とチェック結果

再確認日時: 2026-12-04 11:21 JST 頃（KiCad 10.0.8 `kicad-cli`、`--schematic-parity --refill-zones --severity-all`）。基板ファイルは変更していません。

| 項目 | 結果 |
|---|---|
| ERC | 違反 0 |
| DRC エラー / 未接続 / schematic parity | いずれも 0 |
| DRC 警告 | **シルク警告 13 件**（電気的ルールはクリーン） |
| ネットリスト | `verify/compare_netlist.py` で intended と一致（PASS） |

シルク警告の内訳（2026-12-04 再計測）:

- J1 のシルクが基板端にかかる（USB-C を左端に面一配置したため）: 3 件
- 参照名の重なり（J1 自身、C1 と J2、C2 と D2、D2 と C3）: 8 件
- D2 参照名が C3 パッドのソルダーマスクにかかる: 2 件

製造上は致命的ではありませんが、発注前に参照名位置を直すと読みやすくなります。

## レビュー回答の要約（未反映の修正案）

詳細と根拠は `review_response_v1.md` にあります。ここでは結論と、まだ基板に入れていない提案だけ書きます。

1. **USB-C 電流能力（高）** — 指摘どおり。CC 電圧を読んでいないので、規格上は Default USB 電流（500 mA）までしか保証されない。対策は「5 V/3 A（15 W）以上の USB-C 充電器専用。PC ポートや USB-A→C ケーブルは使わない」とシルク/README で明示すること。CC を ESP ADC で読むのは v2。
2. **ポリヒューズ（高）** — 保持 3 A は 3 A ソースに対して余裕が薄い。50 °C で保持は約 2.3–2.4 A まで下がる。ふだん 1–1.5 A なら 25 °C では足りるが、同一フットプリントの **1812L350/16GR（C7542974）** への交換を推奨（追加の Extended 費用なし）。保持電流を下げると高温で誤トリップしやすく、保護にもならないので非推奨。
3. **サーボ/ESP 分離（高）** — レイアウト上の分離は問題なし。分岐は F1 直後。GND も USB 付近で合流。
4. **コンデンサ・突入（中）** — C1/C2 の配置は妥当。C3 は入力側ではなく ESP 側。合計 580 µF のホットプラグ突入は、実機波形を見て判断する。入力への 10 µF MLCC 追加は非推奨。
5. **SS34（中）** — 目的は逆流防止。0.5 A で発熱は約 0.2 W で問題なし。ESP 側が約 4.5 V になるため、ESP ボードの LDO が AMS1117 系だと余裕がほぼない。**品番確認が必要**。理想ダイオードは必須ではない。
6. **TVS（中）** — 方針は維持。配置は USB コネクタからやや遠く、5 V 側配線が約 0.5 mm と細い。**リードを短く太く（目安 ≤ 3 mm、≥ 1.0 mm）し、C1.2 付近に GND ビアを追加**するのがよい。

### まだ入れていない提案（優先順）

| 順 | 内容 | 状態 |
|---|---|---|
| 1 | シルク/README に「5V/3A 充電器専用」と書く | 未着手 |
| 2 | F1 を 1812L350/16GR（C7542974）へ | 未着手（同一フットプリント） |
| 3 | ホットプラグ波形を実測（VBUS / サーボ 5 V / ESP 5 V、充電器を数種） | 未着手 |
| 4 | ESP ボードの LDO 品番を確認 | 未着手 |
| 5 | D1 のリード短縮・拡幅と GND ビア追加 | 未着手 |
| 6 | C2 を 220 µF/16 V（または 470 µF/10 V）にする選択肢 | 未着手（DNP なので部品選択だけでも可） |
| v2 | CC1/CC2 を ESP ADC へ（J3 の 4 ピン化など）、3 A 検出時のみサーボ許可 | 未着手 |
| v2 | サーボ側ソフトスタート（P-MOS + RC） | 未着手 |

非推奨: 入力への 10 µF MLCC 追加、LM66100 への置換（絶対最大 6 V が TVS クランプより低い）、F1 の保持電流を 2.0/2.6 A に下げる。

## 既知の注意点

- 実機未検証です。
- 3 A コネクタ定格と PTC 保持に対し、最悪電流（約 2.6 A）の余裕は薄い。
- 6 ピン USB-C のデータシートは未照合。
- 太めの USB-C プラグと 5 mm ワッシャーの干渉に注意。
- `verify/netlist.net` の `source` 行に設計時の絶対パスが残っています。再エクスポートで更新されます。
- `scripts/layout.py` は Copper 用の履歴スクリプトです。当時の高さは 21.5 mm のままなので、現在の 24.3 mm 基板に対してそのまま再実行しないでください。パスはリポジトリ相対に直してあります。
- ライブラリテーブルは `${KIPRJMOD}/libs/...` です。J1 の EasyEDA フットプリントと KF301 は `libs/` に同梱済みで、追加の JLC ライブラリ導入は不要です。標準部品（0805、0402、SMA、1812、XH、ラジアル電解、M2 穴）と公式 3D モデルには KiCad 10 公式ライブラリが必要です。

## ローカルでのチェック方法

KiCad 10 の `kicad-cli` を PATH に入れ、リポジトリ根で実行します。

```bash
kicad-cli sch erc --format json -o verify/erc.json usbc-power-split.kicad_sch
kicad-cli pcb drc --format json --schematic-parity --refill-zones --severity-all \
  -o verify/drc.json usbc-power-split.kicad_pcb
kicad-cli sch export netlist --format kicadsexpr -o verify/netlist.net usbc-power-split.kicad_sch
python3 verify/compare_netlist.py verify/netlist.net
```

`--refill-zones` だけでは基板ファイルは上書きされません。ゾーンを書き戻すときだけ `--save-board` を付けてください。

## リポジトリに含むもの / 含まないもの

含む: KiCad ソース、`libs/`、`fab-final/`（ガーバー・BOM・CPL・一式 zip）、`images/`、`intended_netlist.json`、`verify/`、`scripts/layout.py`、`SPEC.md`、`review_response_v1.md`、本メモ、README。

含まない: `.copper/`、`copper-out/`、`log.jsonl`、`*.lck`、`*.kicad_prl`。履歴上に古い `log.jsonl` が残っている場合がありますが、最新ツリーからは外してあります。
