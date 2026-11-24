# Phase 1a 作業ログ

## 引き継ぎと DSL

- 2026-11-24。親台帳、Phase 0 ログ、欠落台帳を確認。受領したコンパイラ／リンターには旧バレーボール作品の話者・能力キーが残っていた。卓球版 `story_dsl.md`、原稿5本、GameState・StoryRunner・StoryScreen を照合し、実行仕様を [STORY_DSL_CONTRACT.md](docs/STORY_DSL_CONTRACT.md) に確定した。
- lint と build に共通のパーサーを使用。現存103イベント・5,044命令を生成。原稿の記法修正は0件、本文差分も0件。
- StoryScreen の参照先を Main が実際に公開する `host.game.story` と `host.save` に合わせた。`bgm`、`se`、`outfit` を画面実行へ接続。ヘッドレスの StoryRunner は分岐・効果・既読と CG 集計を扱う。
- UI Kit は既存の ghost ボタンと配色・枠・フォント設定を再利用して `flat_button`、`style_button`、`SKY_DEEP` を追加。

## 設定・大会データ・フォント

- 県30校、全国27校、各5名の架空名・属性を追加。既存22名と合わせて307名、学校は63校。汎用選手の原版がないため、Phase 0 が balance_defaults から写した戦型ごとの属性形状を使い、県60・全国73の暫定基準と受領 STATE のシード補正を適用した。通年難易度の再現性は未検証。生成根拠は [RECONSTRUCTION.md](docs/RECONSTRUCTION.md) に記録。
- `config/tuning.json` に既存フォールバックを保存し、TuningStore スタブに読み取りを追加。設定画面を実際に開いて7スライダーの生成と全体音量 0 dB の取得を確認。書き込み・永続化は未実装。
- Google Fonts 公式リポジトリから Noto Sans JP と Zen Maru Gothic の OFL 2件を取得。公式 TTF はシェルの通信制限と GitHub コネクタのバイナリ取得制限により取得できなかった。フォント本体2件と4件の tres、および起動時のフォントエラー解消が残る。試行は [font-acquisition.log](reports/phase1a/font-acquisition.log) に記録。

## 検証

指定の Godot 4.7.2 を使用。Godot のユーザーデータ、エディタ設定、キャッシュの XDG ディレクトリを一時領域に分離して再実行した。終了コードは [status.tsv](reports/phase1a/status.tsv)。

| 検証 | 結果 |
|---|---|
| lint / build | 103件、0エラー、0警告。5,044命令を生成 |
| `--headless --path . --import` | 終了0。検証環境のエディタ TCP 待ち受け制約によるエラーが2組 |
| 通常起動 `--quit-after 90` | 終了0、SCRIPT ERROR 0。残る起動エラーはフォント4リソースの読み込み失敗と、その結果の `rp_font` null |
| `tools/test_f0.gd` | F0 TEST OK、252項目成功 |
| `test/test_suite.tscn` | 30項目成功。テスト側の旧参照2箇所を実行契約に合わせた。`Game.story` のイベント辞書を直接走査して全イベントの命令を検査し、団体戦の両校スコアを `wins` で検査 |
| `tools/test_e.gd` | E TEST OK、26項目成功・失敗0。テストは分岐が返すIDを検査 |
| 補足ヘッドレス検証 | 103イベントで選択インデックス0・1・2を指定した309走行が終了。全条件分岐を網羅する試験ではない。メイン画面経由で `sakura_c1` を再生完了し、設定画面を開いた |

結衣の本文存在検査では `yui_r1`、`yui_r2`、`yui_r3`、`yui_r4`、`yui_revise`、`yui_d1`、`yui_end_r`、`yui_end_open`、`yui_end_true` の9件が欠落。E テストはこの本文存在を検査しないため、26項目の中で失敗した項目はない。別検査の個別結果は [story-playback.log](reports/phase1a/story-playback.log) に記録。

起動ログと別に AssetManifest の実ファイルを確認した。音声16件、背景12件、CG 6件、立ち絵・顔90件、フォント・tres 6件が欠落。音声・背景・立ち絵などは、ヘッドレス起動時に再生や表示を試みないものや、存在確認で読み込みを省くものが含まれる。詳細は [missing-assets.tsv](reports/phase1a/missing-assets.tsv)。タイトルは「スマッシュ・スクールガールズ」。git コミットなし。
