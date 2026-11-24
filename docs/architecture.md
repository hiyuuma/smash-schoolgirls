# アーキテクチャ（参照実装: ハルソラ・スパイク）

`templates/godot_core/` に、完成版の実コードを置いている。**丸ごとコピーして名前・データだけ差し替える**のが最短。
行数の目安: game_state 490 / match_sim 645 / match_screen 1070 / roster_screen 748 / story_screen 597 / hub 462。

## 画面フロー

```
title ─ new/continue ─▶ Flow(1年の進行) ──▶ 旬ごとに:
   hub(ホーム) ─ 練習 ─▶ training_screen ─▶ (結果)
              └ 放課後 ▶ after_screen(交流/個別指導/戦術研究/親睦/ケア) ▶ story_screen(イベント)
              └ 部員データ・オーダー ▶ roster_screen
   大会の旬: pre_* イベント ▶ match_screen(準備→試合→結果)×ラウンド数 ▶ 結果イベント
   最終: ending_* ▶ grad_* ▶ summary_screen(顧問ランク) ▶ title
```

- `main.gd`（Control）が画面の切替・トースト・SE/BGM・セーブを担当する**ホスト**。画面は `setup(host, ...)` + `finished` シグナルだけで疎結合にする。
- `flow.gd` は `await` で1年を進める司令塔（旬ループ、大会分岐、敗退時のスキップ）。画面を直接組まず、`host.set_screen()` と `host.play_event(id)` を呼ぶ。
- UI は全てコード生成（`ui_kit.gd` に `panel/button/label/face/chip/bond_meter/StatBar`）。`.tscn` は main だけ。レイアウトは1280x720固定設計、`stretch aspect="keep"`。

## データ駆動
| ファイル | 内容 |
| --- | --- |
| `scripts/data/chars.gd` | キャラ定義（初期能力・ポジション・口調・雑談ライン・特技・覚醒名） |
| `scripts/data/schedule.gd` | 旬テーブル・練習メニュー・大会（ラウンド・対戦校・強さ・スタイル） |
| `config/story.json` | `tools/build_story.py` が `data_src/*.txt` から生成（コミット対象） |
| `config/tuning.json` | チューニング項目（成長倍率、疲労、試合係数など。UIから調整可） |

## GameState（autoload）の要点
- 保存対象: `turn / players{stat,fatigue,injured,bond} / team / scout / flags / lineup / tactics / match_log / seen_events`。`to_dict()/from_dict()` でスロット保存。
- 能力は 6 種: ATK REC SRV BLK SET MEN。`condition_factor(id)` = 疲労による減衰(0.7〜1.0) × 負傷(0.82)。
- 絆はイベント解放と覚醒（試合の必殺プレー）の条件。キャライベントは `_1〜_4`、`_3` 終了で `deep_ID`、`_4` で `awaken_ID` フラグ。
- 最終評価 `final_score()` = 大会結果 + 部員との絆 + チーム成長 + 覚醒人数 → ランク S/A/B/C/D、`final_result()` は `champion/final/nat/pref/...`。

## 試合シミュレーション（match_sim.gd）
- ラリー確率ベース。セットごとの調子乱数、作戦相性表（攻撃×守備×サーブ vs 相手スタイル）、研究度（`scout`）で相手情報が開示される。
- 画面側は `sim` を1ラリーずつ進め、`CourtView` / `BallView` を Tween で演出。モーダル（タイムアウト／交代／指名）は `_await_modal()`。
- ヘッドレス検証用に `debug_auto_play()` を持たせる（全モーダルを自動応答）。**画面クラスに必ず用意する**。
- バランス調整は `scripts/sim_balance.gd`（年間通しの突破率）と `sim_plans.gd`（作戦別勝率）。目標は「良い育成で優勝 / 手抜きで県予選〜全国どまり」。

## 音
- BGM 4 曲（title / home / match / story）を `audio_director.gd` の `play_music("title")` で切替。SE は `sfx_bank.gd`（手続き生成: point, whistle, win, lose, confirm, cheer…）。
- BGM は `generate_music`（先に music-prompter スキルを読む）。mp3 に変換し `assets/audio/` へ。

## Web 書き出しの注意
- `export_presets.cfg` の `include_filter` に `config/*.json`, `localization/*.json`, フォント OFL を入れ、`exclude_filter` に `tools/*, docs/*, data_src/*` を入れる。
- `game-verification.json` と `tools/verify_exported_pack.gd` はテンプレ用のままだと失敗する。本作用に書き換える（`scripts/verify_exported_pack.gd` と `templates/game-verification.json` を参照）。
