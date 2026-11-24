# 検証手順と落とし穴

## 検証の順序（この順で回すと手戻りが少ない）
1. **構文**: `godot --headless --import` → エラー出力が空。`godot --headless --quit-after 120` でメイン起動エラーなし。
2. **字形**: `python3 tools/check_glyphs.py`（`OK` になるまで）。
3. **画面別スモーク**: `tools/smoke_match.gd`（試合）, `tools/smoke_roster.gd`（部員・編成）。`godot --headless -s tools/smoke_xxx.gd`。
4. **年間ボット**: `godot --headless -s tools/bot_playthrough.gd -- <seed> <good|lazy>`。約 3 分/本。**5 本並列**（`cp -r` で作業コピーを分けて実行。セーブ領域は共有だが問題なし）して結果の分布を見る。
   - 目標分布: good → 優勝/準優勝、lazy → 県予選〜全国出場止まり。偏りは `config/tuning.json` と `schedule.gd` の相手強さで調整（`sim_balance.gd`, `sim_plans.gd`）。
   - 停滞判定は**実時間**（`delta / Engine.time_scale`）。`Engine.time_scale = 12` で進める。
   - ボットは `title_screen.choice.emit("new","")`（確認ダイアログを避ける）、`hub.finished.emit("train"|"after")`、`training._on_ok()`、`after._on_pick()`、`match.debug_auto_play()`、`summary` 到達で終了。
5. **実描画キャプチャ**: `xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-driver opengl3 --resolution 1280x720 -s tools/capture_screens.gd` → `/tmp/shots/*.png`。PIL で 2 列のコンタクトシートにして目視。ホームは立ち絵フェードインを待つため待機を長くする。
6. **ブラウザ**: `preview-build.mjs` 後にプレビューURLを開き、タイトルが表示されることを確認（クリック操作は座標ずれで効かないことがある。画面確認は 5 で代替）。
7. **パック**: `node $R/verify.mjs`（source）→ `save-release.mjs` → `node $R/verify.mjs --pack`。

## 実際にハマった点
| 症状 | 原因 / 対処 |
| --- | --- |
| ヘッドレスで一部の試合が進まない | ケガ人が多く 7 人揃わず `_start_match` が拒否 → **ケガをおして出場**（`condition_factor` ×0.82）に変更。詰み（ソフトロック）は必ず潰す |
| ホームで立ち絵が白く霞む | wrap_label を含む吹き出し PanelContainer が縦に伸び、立ち絵を覆った → `custom_minimum_size.x` を与え `reset_size.call_deferred()` |
| 縦長ブラウザで立ち絵が切れる | `stretch/aspect="expand"` が原因 → `"keep"` + `default_clear_color` を暗色 |
| `-s` スクリプトで `Identifier not found: GameState` 等 | autoload を `preload` 経由でコンパイルすると未登録。画面クラスは実行時に `load()` する |
| heredoc で書いた .gd のインデントが消える | 端末がタブを補完として解釈。**.gd は `write` ツール**で書く。Python 置換で挿入する場合は `\t` エスケープを使う |
| ① などの丸数字が豆腐になる | JIS 外の文字。`check_glyphs.py` で検出し置換 |
| `save-release` が "existing staged edits" | 事前に `git add` していた → `git reset -q` |
| `save-release` が "Project storage is not configured" | プロジェクト環境が読み込まれていないシェル。**最初から使っている named session**（cwd を project に指定）で実行 |
| `preview-build` が "preview server is unavailable" | `server.mjs` を `service=true` で常駐起動（`GAME_RUNTIME` を絶対パスで直接指定し、`$GAME_RUNTIME` を同一コマンド内で展開しない） |
| `npm run preview:build` が旧パスで失敗 | ランタイムの SHA が更新済み。`ls ~/.manus-addons/manus-webdev-*/runtime/game-dev` で現行を見つけ、`GAME_RUNTIME=<path> node <path>/preview-build.mjs` |
| `verify --pack` が "Game source changed" | 保存後に編集した → もう一度 `save-release` してから `--pack` |
| テンプレの `verify_exported_pack.gd` が失敗 | 「Generic Game Template」前提。本作用に書き換え（`scripts/verify_exported_pack.gd`） |
| Godot `:=` 型推論エラー（辞書の添字結果） | `var x: String = {...}[key]` と明示 |

## 納品チェックリスト
- [ ] `webdev.config GET config` が `build.command="true"`, `outputDirectory="site"`
- [ ] ロード画面が専用（背景・タイトル・日本語）。ファビコンが専用
- [ ] `game-sharing.json` + `assets/share/og.png` + `favicon.png`、`POST game/sharing/prepare`
- [ ] `game-verification.json` が実在テストを指す
- [ ] `save-release.mjs` → `verify --pack` → `git push origin <sha>:refs/heads/main` → `GET game/sharing/releases/<sha>` が `gamePublishReady:true`
- [ ] 最終 `preview-build` でプレビューが最新
- [ ] 最終報告は「確認済み」と「ブラウザ実操作・音・スマホは未確認」を分けて書く
