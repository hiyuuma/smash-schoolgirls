# Phase 0 欠落台帳

`reports/phase0/res-references.tsv` の「欠落」は実ファイル未配置、「スタブ」は API のみ復旧。個々のファイル名と参照元の行を含む。表の深刻度は Phase 0 時点の利用箇所で判定した。

## スクリプト、シーン、設定

| 項目 | 深刻度 | 根拠 | Phase 1 での補完 |
|---|---|---|---|
| `autoload/tuning_store.gd` 本実装 | 起動ブロック | project.godot autoload、audio_director の購読、settings_screen の読み書き | 原版と永続化形式を回収。現在は明示スタブで、Phase 1a で読み取りのみ config/tuning.json の既定値と呼び出し元フォールバックに対応、書き込みは警告。 |
| `scripts/manus/preview/tuning_adapter.gd` 本実装 | 起動ブロック | project.godot の TuningBridge。外部公開 API の呼び出しは受領スクリプト内で未確認 | プレビュー環境の契約を回収。現在は Node の明示スタブ。 |
| `scripts/manus/browser_bgm_player.gd` 本実装 | 起動ブロック | audio_director.gd:3,45–52,73,108 | Web 対応ループ・ストリームキャッシュの実装を回収し、Web で検証。現在は AudioStreamPlayer と属性・空のキャッシュ解放 API の明示スタブ。 |
| `scripts/data/chars.gd` 本実装 | コンテンツ欠落 | story_screen.gd:4,425,445,474,484,491 | 旧データと Cast との責務を照合。現在は `has, sprite_path, display_name, color_of` を Cast に委譲する明示スタブ。 |
| `scripts/ui/training_screen.gd` | 軽微 | capture_screens.gd:40–43 | 旧キャプチャが期待する setup(main) の原本を回収するか、稼働版の画面に合わせてキャプチャを更新。 |
| `scripts/ui/after_screen.gd` | 軽微 | capture_screens.gd:50–53 | 旧キャプチャ用の原本回収またはキャプチャ更新。 |
| `scripts/ui/summary_screen.gd` | 軽微 | capture_screens.gd:92–97 | 旧キャプチャ用の原本回収またはキャプチャ更新。 |
| `scripts/ui/save_dialog.gd` | 軽微 | capture_screens.gd:100–104 | 旧キャプチャ用の原本回収またはキャプチャ更新。 |
| `scripts/manus/game_fonts.gd` | 軽微 | manus_font_theme.gd:3,10,28。STATE に旧 autoload 廃止の記録 | 旧テーマスクリプトを使う場合に `create_theme`・`apply_world_label` とフォント一式を回収。 |
| `scenes/main.tscn` の原版 | 軽微 | project.godot と main.gd | Phase 0 の Control シーンで参照復旧済み。原版が見つかればノード・シグナル構成を差分確認。 |
| `tests/bot_year.tscn` | 軽微 | PLAN_E.md:60、STATE、受領 `bot_year.gd` は Node | 通年試験のシーン原版を回収、またはスクリプトを接続したテストシーンで再検証。 |
| Manus 補助ツールの相対依存と `assets.lock.json` | 軽微 | tools/*.mjs と受領 .gitignore。欠落モジュールは reports/phase0/manus-tool-dependencies.tsv | Manus の同一版ツール・ロックファイルを回収。Phase 0 の Godot 起動・F0 からは独立。 |
| `config/cast_full.json` の未確定値 | コンテンツ欠落 | cast.gd の初期値・配色の読み取りとフォールバック | 24 対象と 6 関係者を再構築済み。初期絆・信頼の未確定値、未証明の色、C28 の ID を原版と照合。 |
| `config/relationships_full.json` の原版 | 軽微 | cast.gd:38–52、profile_screen.gd:172–186、test_f0.gd | パック由来の 53 件は再構築済み。原版が見つかれば措辞・順序・ID を照合。 |
| `config/roster.json` の汎用校・汎用選手、`style_ja` | コンテンツ欠落 | tournament.gd:140–205、competition.gd:57–62、roster_screen.gd:97、test_suite.gd:66–70 | 県 `p00..p29`、全国 `n00..n26` の学校と選手を復旧。個人戦では各県校に最低 2 名必要。テストの `p00_0` と 300 人以上の要求、学校ラベル、能力値と練習・大会の収支を照合。 **Phase 1aで解消。県30校・全国27校、各5人、計307選手と戦型表示名を配置。生成データの根拠は RECONSTRUCTION を参照。** |
| `config/tuning.json` | コンテンツ欠落 | verify_exported_pack.gd:30、設定画面、Game.tune | 本実装と設定原版を回収し、初期値・永続化・キーを照合。 **Phase 1aで解消。初期値を配置し、スタブが読み込む。永続化は上の項目に残す。** |
| `config/story.json` | コンテンツ欠落 | game_state.gd:45–46、main.gd のイベント再生、verify_exported_pack.gd:28 | 本番と同一版の DSL コンパイラ・再生側を回収し、現存原稿と欠落分を統合。 **Phase 1aで解消。現存103イベントをビルド済み。欠落原稿は原稿欄を参照。** |

## 画像・音・フォント

| 項目 | 深刻度 | 根拠 | Phase 1 での補完 |
|---|---|---|---|
| BGM／SE 16 件 | コンテンツ欠落 | asset_manifest.gd、audio_director.gd の CUES | 正規の Ogg を回収。個別参照は TSV。 |
| 背景 12 件 | コンテンツ欠落 | asset_manifest.gd と画面／ストーリーの背景参照 | 正規の WebP を回収。動的参照の具体名は原稿と併せて照合。 |
| CG 6 件 | コンテンツ欠落 | asset_manifest.gd、gallery_screen.gd、verify_exported_pack.gd | 桜・茜・楓子の `_f`・`_d` をそれぞれ回収。恋愛 `_r` は 3 名とも受領済み。 |
| 立ち絵・顔の明示参照 90 件 | コンテンツ欠落 | asset_manifest.gd、Cast.sprite_path / face_path、verify_exported_pack.gd | TSV の個別パスに合わせて回収。衣装通常絵と表情差分、補助人物の通常絵と顔を区別して確認。 |
| フォントの明示参照 6 件、OFL 同梱物 | コンテンツ欠落 | main.gd:25、ui_kit.gd、manus_font_theme.gd、export_presets.cfg | NotoSansJP/ZenMaruGothic のサブセット、4 件の tres と対応するライセンス文を回収。タイトル起動で regular の読み込みエラーを観測。 **Phase 1aで公式 OFL 2件を取得。フォント本体2件は取得経路の制約で未配置。tres 4件と起動時のフォントエラー解消は残件。** |
| 第 2 波以降の追加素材 | コンテンツ欠落 | F 計画書の第 2〜5 波、asset_manifest の現行収録範囲 | 第 2 波 CG 原画と通常立ち絵の所在は配置マップで確認。追加予定の顔・表情・CG は各波の実装時に正規名と実在を照合。 |

## 原稿

- **コンテンツ欠落** — 第 1 波の澪・めぐみ・琴子・ほのかの 112 件（各 28 件）。`tools/gen_wave1.py` の SLOTS と F 計画書を根拠とする。Phase 1 では Manus 原稿を回収し、未回収分を承認済みの原稿工程で補う。
- **コンテンツ欠落** — 結衣の 9 件。`r1`〜`r4`、`revise`、`d1`、`end_r`、`end_open`、`end_true`。PLAN_E・E_PROGRESS・test_e を根拠に、現存の共通・友情原稿と統合する。
- **コンテンツ欠落** — ルート共通 `com_01`〜`com_09` と `end_normal` の 10 件。calendar.gd:19–20 と game_state.gd:532 に参照がある。受領原稿は 103 件で、E の記録 122 件との差 19 件は結衣 9 件とこの 10 件に一致する。Phase 1 では共通イベントのフラグと通年進行を原版で照合する。
- **コンテンツ欠落** — 第 2〜5 波の本文。F 計画書の追加対象で、第 2・3 波はアウトライン／生成スクリプトを受領。F0 台帳の本文 131 件とは別に、各波の承認済み工程で扱う。

実在 103 件と欠落 131 件のイベント ID は `reports/phase0/story-events.tsv`。

## 検証で分かった既存コードの問題

| 分類 | 深刻度 | 根拠と Phase 1 での扱い |
|---|---|---|
| 元コード起因 | 起動ブロック | competition.gd:28–29 のインデント不整合で flow.gd:7 の preload が失敗。main.gd:61 の `new()` まで波及し、タイトルに到達しない。原本照合後に修正し、通常起動を再確認する。 **Phase 0検収で解消済み。Phase 1aで通常起動に SCRIPT ERROR がないことを再確認。** |
| 元コード起因 | コンテンツ欠落 | story_screen.gd:145,147,154,534,575,590 が受領 ui_kit.gd にない `flat_button`・`style_button`・`SKY_DEEP` を参照。同一版の UI とシナリオスクリプトを照合する。 **Phase 1aで解消。既存UI規約を再利用し、3 API を追加。** |
| 元コード起因 | コンテンツ欠落 | 受領 build_story.py と lint_story.py の方言が原稿と不一致。コンパイラは `bgm daily` で停止。DSL の読み書きを同一契約に揃える。 **Phase 1aで解消。lint と build は同じパーサーを使用。画面で BGM・SE・衣装を解釈する。** |
| 欠落起因 | コンテンツ欠落 | 通常起動では `story.json` と `jp_regular.tres` が欠落。F0 検査も `story.json` の欠落を出力する。上の設定・フォント項目に従って回収する。 **Phase 1aで story.json 欠落を解消。フォントは上の項目に残す。** |
| 構造起因・対処済み | 軽微 | 立ち絵の元拡張子とファイル実体が不一致。プロジェクト内の 19 点を PNG に再符号化し、再インポートで画像エラーが消えた。 |
| 検証環境起因 | 軽微 | import の TCP 待ち受けはサンドボックスで失敗。単体 `--check-only` の一部は autoload 名未解決だが、通常のプロジェクト文脈で当該 4 本がインスタンス化可能と確認した。 |

詳細は `reports/phase0/` の `boot.log`、`runtime-load.log`、`check-status.tsv`、`import-initial.log`、`import.log` を参照。
