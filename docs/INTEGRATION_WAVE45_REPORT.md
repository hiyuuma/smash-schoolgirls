# 第4波・第5波 ゲーム側統合レポート

担当: Devin SWE-2 medium ／ 作業ディレクトリ: `shiorally/`
ブリーフ: `docs/INTEGRATION_WAVE45_BRIEF.md`

## 実装済み

- `scripts/data/cast.gd`
  - `HEROINES` を24人（完全版）に拡張。`ALL_TARGETS` の波順に合わせ `kuyo mahiru iori mei yuzuha naho aoi renka` を追加。これで `HEROINES` = `ALL_TARGETS`。
  - `NAMES` に新規8人の表示名を追加（`renka` は既存）。
  - `COLORS` に `kuyo mahiru iori mei yuzuha naho aoi` のテーマ色を追加（`renka` は既存）。
- `scripts/flow/story_runner.gd` / `scripts/ui/story_screen.gd`
  - `goto`/`if`/選択肢ジャンプのラベルがジャンプ元の命令自身を指す場合、無限ループせず次の命令へ進める防御を追加（後述の `renka_r3` 原稿バグの吸収。実機再生でも同じ自己ループでフリーズするため両方に適用）。
- `tests/bot_year.gd`: 新規8人 × (r, f) の16構成を追加し、計48構成を実行するよう更新。
- `tools/test_f0.gd`: 実装人数を16→24に更新。`is_implemented("kuyo"/"renka")` を true に変更し、花篝・翠嶺・筑海・星鳳各校の実装対象数（各2人）のチェックを追加。

## 確認済み（コード上の対応不要を検証）

- `config/cast_full.json`: 新規8人の `targets` エントリは、既存16人の多数派と同一フィールド群（`cid full_name grade id name profile reading result_profile_id role route_ids school school_id skill_desc skill_id skill_name wave`）をすべて保持。`initial_bond`/`initial_trust` は第1波でも一部のみの任意項目で、既定値5.0が効く。補填不要と判断。
- `HEROINES` 参照箇所はすべて動的列挙で、人数ハードコードなし:
  - `autoload/game_state.gd` — `new_game` 初期化、旧セーブ移行、`next_event`/`_route_event`/`next_message`/`availability`/`has_met`/`ending_event`/`final_rank` が24人に自動拡張。他校の対象は `com_02`（合同練習）で met 扱い、平日は会えない・合同日と祝日のみ交流、の既存ルールが新規8人（全員ライバル校）にそのまま適用される。
  - `hub_screen.gd` — ルート選択・交流・告白・夜連絡・雑談抽選が `Cast.HEROINES` / `targets_for_school` ベース。
  - `title_screen.gd` — `GROUPS` は新規8人（「花篝・翠嶺」「筑海・星鳳」グループ）をすでに含む。`_title_cast` は実装済みから4人を補充。フッタは `24人版` を表示。
  - `gallery_screen.gd` / `result_screen.gd` / `roster_screen.gd` — 動的生成。CG・顔アイコン欠損は既存フォールバックで処理。
- 立ち絵フォールバック: `sprite_path()` の3段フォールバック（衣装+表情 → 衣装+normal → `<id>_normal.webp`）により、新規8人は全素材欠落のため null テクスチャ（非表示）に落ち、`UI.tex` が null を返しても描画側はエラーにならない。`NO_SPRITE` は `hiyori` のみのまま（新規8人に show 禁止指定なし）。
- シナリオ: `config/story.json` は全24人について `c1〜c6 s1 s2 r1〜r4 f1〜f4 d1 revise msg1〜6 end_true/r/f/open` の28イベントを同一命名で保持（計682イベント）。内容は未改変。

## 検証済み

- `godot --headless -s tools/test_f0.gd` → `F0 TEST OK`（257 PASS・0 FAIL。cast 契約・24人初期化・セーブ往復・旧セーブ移行・関係53件ロードを含む）。
- `godot --headless -s tools/test_e.gd` → `E TEST OK`（結衣の解放・ルート・TRUE END分岐の回帰）。
- `godot --headless tests/bot_year.tscn` → 全48構成で一年を完走。**新規8人を含む全構成で r は `couple_*` + `*_end_true`、f は `friend_pact` + `*_end_true` に到達**（初回実行では `renka_r` のみ `renka_end_open` で不合格。原因特定・修正後の再実行で全48合格）。`SCRIPT ERROR`/`ERROR` 0件。
- 通常起動 `godot --headless --quit-after 180` → `SCRIPT ERROR`/`ERROR` 0件。

## 未検証

- 実描画でのUI見た目（24人になった交流メニュー・タイトル群像のレイアウト、立ち絵未制作キャラの空表示）。ヘッドレスではクラッシュしないことを確認済みだが、目視確認は未実施。
- Web エクスポートでの動作（配布行為は禁止事項のため未実施）。
- 人手プレイでのバランス（ボットが取る最適解以外の選択肢経路）。

## 未制作・既知の問題

- 【シナリオ側の問題として報告】`data_src/story_renka_romance.txt`（→ `config/story.json` の `renka_r3`）の原稿バグ: `:YES` ラベルが `if flag confess_ok goto YES` 行の直前に置かれており、ラベルが `if` 命令自身を指す。`confess_ok` 成立時に自己ジャンプの無限ループになり、`fx flag dating` と YES ブロックに到達しない（ボットでは5000ステップ上限で打ち切られ、実機ではイベントループがフリーズする）。意図は `goto YES2`（次行の YES ブロック先頭）と推測される。シナリオ本文の改変は禁止のため、実行側（`story_screen`/`story_runner`）で「ジャンプ先がジャンプ元自身なら次の命令へ進める」防御で吸収した。全682イベントを走査した結果、自己ジャンプするラベルは `renka_r3` の1件のみ。原稿側を `goto YES2` に修正するかどうかはシナリオ工程側の判断事項。
- 立ち絵: 新規8人の `<id>_<outfit>_<expr>.webp` 系が未制作。フォールバックで非表示になるのみで実行時エラーなし。
- 顔アイコン: 新規8人の `*_face.webp` 未制作。`UI.face` の頭文字フォールバックで表示。
- CG: 新規8人の `cg_<id>_{r,f,d}` 未制作。ギャラリーでは「？ 未解放」表示。
- 雑談 `CHAT`: 新規8人の個別セリフは未追加。`chat_lines()` の汎用フォールバック（8行）が使われる。
