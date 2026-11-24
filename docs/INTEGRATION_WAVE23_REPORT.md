# 第2波・第3波 ゲーム側統合レポート

担当: Devin SWE-2 medium ／ 作業ディレクトリ: `shiorally/`
ブリーフ: `docs/INTEGRATION_WAVE23_BRIEF.md`

## 実装済み

- `scripts/data/cast.gd`
  - `HEROINES` を16人に拡張。`ALL_TARGETS` の波順に合わせ `tsumugi rio hiyori chikane suzu koharu hinata nagisa` を追加。
  - `NO_SPRITE` を新設し `hiyori` を登録。`has_sprite()` は false、`sprite_path()` は `""` を返す。`story_screen._show_sprite` も `Chars.has(id)` でガードし、ひよりの `show`/`expr` 命令を受理しつつ描画しない。
  - `sprite_path()` のフォールバックを3段化（衣装+表情 → 衣装+normal → `<id>_normal.webp`）。衣装差分の無い新規キャラでも単一素材があれば使い、全滅なら従来どおり null テクスチャ（非表示・エラーなし）。
  - `COLORS` に `rio hiyori chikane koharu hinata nagisa` のテーマ色を追加（`suzu` `tsumugi` は既存）。
- `tests/bot_year.gd`: 新規8人 × (r, f) の16構成を追加し、計32構成を実行するよう更新。
- `tools/test_f0.gd`: 実装人数・汐風実装数・セーブ往復の期待値を16人版に更新。

## 確認済み（コード上の対応不要を検証）

- `config/cast_full.json`: 新規8人の `targets` エントリは、第1波の多数派（megumi/kotoko/honoka 等）と同一フィールド群（`cid full_name grade id name profile reading result_profile_id role route_ids school school_id skill_desc skill_id skill_name wave`）をすべて保持。`initial_bond`/`initial_trust` は第1波でも sakura/yui/mio のみが持つ任意項目で、欠損時は `Cast.initial_bond/initial_trust` の既定値 5.0 が効く。補填不要と判断。
- `HEROINES` 参照箇所はすべて動的列挙で、人数ハードコードなし:
  - `autoload/game_state.gd` — `new_game` 初期化、`from_dict` の旧セーブ移行（不足分を追加）、`final_rank` の `skill_/g_` フラグ集計が16人に自動拡張。
  - `hub_screen.gd` — ルート選択・交流・告白・夜連絡・雑談パートナー抽選が `Cast.HEROINES` / `targets_for_school` ベース。
  - `title_screen.gd` — `GROUPS` は新規8人をすでに含む。`_title_cast` は実装済みから4人を補充するため16人で破綻しない。フッタは `%d人版` が 16 を表示。
  - `gallery_screen.gd` / `result_screen.gd` / `roster_screen.gd` — 動的生成。CG・顔アイコン欠損は既存の「？ 未解放」・頭文字フォールバックで処理。
- シナリオ: `config/story.json` は全16人について `c1〜c6 s1 s2 r1〜r4 f1〜f4 d1 revise msg1〜6 end_true/r/f/open` の28イベントを同一命名で保持。

## 検証済み

- `python3 tools/lint_story.py` / `config/story.json`：ブリーフ記載の再生成済み状態（458イベント）を前提に、イベント内容は未改変。
- `godot --headless -s tools/test_f0.gd` → `F0 TEST OK`（cast 契約・初期化・セーブ往復・旧セーブ移行・関係53件ロードを含む）。
- `godot --headless -s tools/test_e.gd` → `E TEST OK`（結衣の解放・ルート・TRUE END分岐の回帰）。
- `godot --headless tests/bot_year.tscn` → 全32構成で一年を完走。**新規8人は r 16構成すべて `couple_*` + `*_end_true`、f 16構成すべて `friend_pact` + `*_end_true` に到達**（既存8人も同様に全合格）。夏結果は t2/t3、rank S/A。`SCRIPT ERROR`/`ERROR` 0件。
- 通常起動 `godot --headless --quit-after 180` → タイトル到達まで `SCRIPT ERROR`/`ERROR` 0件。

## 未検証

- 実描画でのUI見た目（16人になった交流メニュー・タイトル群像のレイアウト、立ち絵未制作キャラの空表示）。ヘッドレス実行ではクラッシュしないことを確認済みだが、xvfbキャプチャによる目視確認は未実施。
- Web エクスポートでの動作（配布行為は禁止事項のため未実施）。
- 人手プレイでのバランス（ボットが取る最適解以外の選択肢経路）。

## 未制作・既知の問題

- 立ち絵: `suzu koharu hinata nagisa` の `<id>_<outfit>_<expr>.webp` 系が未制作。フォールバックで非表示になるのみで実行時エラーなし。`suzu_normal.webp` は既存のため新フォールバック経由で表示可能。
- 顔アイコン: 新規8人の `*_face.webp` 未制作。`UI.face` の頭文字フォールバックで表示。
- CG: 新規8人の `cg_<id>_{r,f,d}` 未制作。ギャラリーでは「？ 未解放」表示。
- 【シナリオ側の問題として報告】ブリーフ仕様では「hiyori は DSL で show 禁止」だが、`data_src/story_hiyori_*.txt`（→ `config/story.json`）に `show/expr hiyori` 命令が35件存在する。シナリオ本文の改変は禁止のため、ゲーム側で受理して描画しない（`NO_SPRITE`）形で吸収した。本文を仕様に合わせるかどうかはシナリオ工程側の判断事項。なお `hiyori_uniform/sport_normal.webp`（仮素材）も `assets/chars/` に存在するが、仕様に従い参照しない。
- 雑談 `CHAT`: 新規8人の個別セリフは未追加。`chat_lines()` の汎用フォールバック（8行）が使われる。
