# 最終QA報告書 — 『スマッシュ・スクールガールズ』

実施日: 2026-11-26（JST）。実施: Muse（司令塔・検収）＋ Devin SWE-2 medium（TuningStore 実装）。

## 検証済み（すべて合格）

| 項目 | 方法 | 結果 |
|---|---|---|
| シナリオ全体 | lint＋build_story | 682イベント・lint 0/0 |
| 共通基盤 | tools/test_f0.gd | 257 PASS / 0 FAIL |
| E工程互換 | tools/test_e.gd | OK |
| 通年プレイ到達性 | tests/bot_year.gd | 48構成（24人×恋愛/友情）すべて TRUE END 到達 |
| 97エンディング | tools/test_endings.gd（新規） | 201 PASS / 0 FAIL（24人×4種＋ノーマル、分岐条件と境界、実在確認） |
| 設定の永続化 | tools/test_tuning.gd（新規、Devin実装） | 19 PASS / 0 FAIL（保存・再読込・クランプ・未知id・破損耐性・リセット） |
| セーブ移行 | tools/test_save_migration.gd（新規） | 48 PASS / 0 FAIL（4人版形式の旧セーブ→24人へ補完、既存値保持、往復保存） |
| 素材の実在 | asset_manifest 照合＋目視 | 立ち絵144枚・顔アイコン24人分・背景12枚・CG 72件すべて配置済み |
| 実描画 | tools/capture_qa.gd（新規）で 1280×720／390×844／390×763 を撮影 | 全解像度スクリプトエラー0件。タイトル／物語（部室・大会会場）／設定画面を目視確認 |
| Windows ビルド | Godot 4.7.2 export（Windows Desktop プリセット追加） | SmashSchoolgirls.exe 322MB 生成成功。zip（247MB、SHA-256 先頭 191bb29c21140845）を goal files に配置 |
| Web ビルド | Godot 4.7.2 export（Web プリセット） | dist/ に生成成功（pck 213MB＋wasm 38MB）。公開はユーザー指示待ち |
| GitHub | private repo hiyuuma/smash-schoolgirls へ push | 完了（eef02d7） |

## 実装済みの変更

- TuningStore 本実装（autoload/tuning_store.gd）: user://tuning_overrides.json への保存・再読込・型検証とクランプ・reset_all()・破損耐性を実装。詳細は docs/FINAL_QA_TUNING_REPORT.md。
- export_presets.cfg に Windows Desktop プリセットを追加。

## 未検証・残件

- **音声（BGM 6曲・SE 6種）**: 未制作。Suno をユーザーのブラウザ経由で作る方式で、ユーザーが後日に回すと決定（2026-11-26）。音声ファイルが無い状態でもゲームは動作する（AudioDirector は欠落を許容）。マニフェスト上の audio 参照は未実在のまま。
- **Windows 実機での初回起動確認**: 未実施（ユーザーの Windows 環境での確認待ち。RC2/RC3 と同じ残件の型）。
- **章タイトル表示の軽微な見栄え**: 390px 幅では章タイトル文字列（例「4月1日 学生コーチ就任」）が画面幅を超えて両端が切れる。表示のみの問題で、進行には影響しない。修正するかはユーザー判断。
- 旧キャプチャ用スクリプト tools/capture_screens.gd は現行の状態モデル（day/slot 制）に追随しておらず使用不可だったため、最終QAでは tools/capture_qa.gd を新設した。capture_screens.gd の更新はしていない。

## 公開について

公開はユーザーの明示指示があるまで行わない（決定済み）。Web ビルドはローカル dist/ にあるのみ。
