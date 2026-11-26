# 最終QA ブリーフ: TuningStore 本実装（書き込み・永続化）

## 現状
`autoload/tuning_store.gd` はスタブ: `config/tuning.json` の既定値を読み取るだけで、`set_value` は警告を出すのみで何も保存しない。設定画面（音量スライダー、ミュート、画面演出トグル）を操作しても再起動で失われる。

## 実装要件
1. **読み取り**: 既定値は従来どおり `res://config/tuning.json`。ユーザー上書きは `user://tuning_overrides.json` に保存し、起動時に読み込んで既定値に重ねる。`get_value(id, fallback)` は 上書き → 既定値 → fallback の順で返す（現行の呼び出し側の挙動を壊さない）。
2. **書き込み**: `set_value(id, value)` は値を検証して上書き辞書に保存し、直ちに（または遅延なく）`user://tuning_overrides.json` へ永続化する。未知の id は保存しない（警告のみ）。
3. **検証・クランプ**: `config/tuning.json` の既定値の型に合わせる。数値キーは妥当な範囲にクランプする: 音量 `audio.*.volume_db` は -60.0〜0.0、`ui.text_speed` は 5.0〜200.0、`gameplay.growth`/`rival_growth`/`bond_gain` は 0.1〜5.0、閾値系（confess/skill の bond/trust）は 0.0〜100.0。真偽キーは bool のみ受理する。
4. **シグナル**: 既存の `value_changed(id, requested, active)` を、値が実際に変わったときに発火する。requested は要求値、active はクランプ後に適用された値。
5. **リセット**: 全上書きを消して既定値に戻す `reset_all()` を追加する（設定画面への組み込みは不要、API のみ）。
6. **破損耐性**: `user://tuning_overrides.json` が壊れている／型が違う場合は無視して既定値で起動する（クラッシュさせない）。

## 呼び出し側（変更しないこと）
- `scripts/ui/settings_screen.gd`: スライダー／トグルから set_value、初期表示に get_value。
- `autoload/audio_director.gd`: バス音量とミュートに get_value。
- `autoload/game_state.gd`: get_value ラッパー経由で gameplay 系を読む。

## 検証（必須）
- ヘッドレスで検証スクリプトを書き、次を確認して結果を報告すること: (a) set_value した値が再インスタンス化（再読み込み）後も get_value で返る、(b) 範囲外の値がクランプされる、(c) 未知 id が保存されない、(d) 壊れた上書きファイルでも起動できる、(e) reset_all で既定値に戻る。
- 既存の検証を壊さないこと: `tests/test_f0.gd`、`tests/test_e.gd`、通年 bot（`tools/` 配下の実行方法は既存ドキュメント参照）が従来どおり通ること。通常起動（ヘッドレス）でエラー0件。
- 節目ごとに git commit すること（このVMではセッションが切れることがあるため）。

## 報告
`docs/FINAL_QA_TUNING_REPORT.md` に、実装内容・検証結果（実行コマンドと結果）・残課題を書くこと。実装済み／検証済み／未検証を分けて書くこと。

## 禁止事項
- Vertex AI / Gemini の使用禁止。
- `config/tuning.json` の既定値の変更禁止。
- 呼び出し側3ファイルの変更は、どうしても必要な場合のみ最小限にし、理由を報告に明記すること。
