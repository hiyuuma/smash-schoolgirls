# 最終QA 報告: TuningStore 本実装（書き込み・永続化）

実施日: 2026-11-26 / 対象: `autoload/tuning_store.gd`（ブリーフ: `docs/FINAL_QA_TUNING_BRIEF.md`）

## 実装済み

- **読み取り**: 既定値は従来どおり `res://config/tuning.json`。起動時（初回アクセス時の遅延ロード）に `user://tuning_overrides.json` を読み、検証済みの既知キーのみ既定値へ重ねる。`get_value(id, fallback)` は 上書き → 既定値 → fallback の順。呼び出し側3ファイル（settings_screen.gd / audio_director.gd / game_state.gd）は無変更。
- **書き込み**: `set_value(id, value)` は型検証・クランプ後に上書き辞書へ保存し、即座に `user://tuning_overrides.json` へ `JSON.stringify` で永続化。未知 id は警告のみで保存しない。
- **検証・クランプ**: 既定値が bool のキーは bool のみ受理。数値キーは int/float を受理し `audio.*.volume_db` −60〜0、`ui.text_speed` 5〜200、`gameplay.growth/rival_growth/bond_gain` 0.1〜5、`gameplay.confess_*/skill_*` 0〜100 にクランプ。
- **シグナル**: `value_changed(id, requested, active)` は実効値が変化したときのみ発火。requested=要求値、active=クランプ適用後の値。
- **リセット**: `reset_all()` で上書きを全消去しファイルも削除、変更のあったキーは `value_changed` を発火。
- **破損耐性**: `JSON.new().parse()` で解析失敗・非辞書・未知キー・型違いキーを個別に無視し、クラッシュ・ERROR ログなしで既定値起動。
- **補足**: `-s` スクリプト実行など `_ready` 前にアクセスされる経路に備え、ロードは `_ensure_loaded()` による遅延初期化。

## 検証済み（実行コマンドと結果）

Godot 実行ファイル: `/home/hatch/.local/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64`（v4.7.2 stable）

- `godot --headless -s tools/test_tuning.gd`（新規: `tools/test_tuning.gd`、19項目）
  → `TUNING TEST: 19 PASS, 0 FAIL` / `TUNING TEST OK`。SCRIPT ERROR / ERROR 0件。
  - (a) `set_value("audio.master.volume_db", -12.0)` → 別インスタンス再読み込み後も `get_value` が -12.0 を返すことを確認（永続化 OK）
  - (b) 範囲外クランプ: volume +10→0.0 / −100→−60、text_speed 999→200、growth 0→0.1、confess_bond 150→100。bool キーへの文字列・数値キーへの文字列は拒否
  - (c) 未知 id `bogus.id` は保存されず `get_value` は fallback を返す（ファイル内キー数も不変）
  - (d) 壊れた JSON・配列 JSON は無視して既定値起動、混在辞書は正当キーのみ採用
  - (e) `reset_all()` で既定値復帰・ファイル削除を確認
- `godot --headless -s tools/test_f0.gd` → `F0 TEST OK`（FAIL / SCRIPT ERROR 0件）
- `godot --headless -s tools/test_e.gd` → `E TEST OK`（FAIL / SCRIPT ERROR 0件）
- `godot --headless tests/bot_year.tscn` → 全48構成が一年を完走。RESULT 48件すべて `*_end_true`（r は couple、f は friend）。SCRIPT ERROR / ERROR 0件
- `godot --headless --quit-after 180` → 終了コード 0、SCRIPT ERROR / ERROR 0件

## 未検証・残課題

- 設定画面での実機操作（スライダー→永続化→再起動→初期位置復元）はヘッドレス範囲外のため未検証。API レベルでは永続化を確認済み。
- `reset_all()` は API のみ実装。設定画面への組み込みはブリーフの範囲外。
- `audio_director.gd` は `value_changed` を受けて音量を再適用する既存実装のため、今回の発火条件（実効値が変化したときのみ）で挙動は従来と同等。
- 呼び出し側3ファイルの変更: なし。`config/tuning.json` の既定値変更: なし。
