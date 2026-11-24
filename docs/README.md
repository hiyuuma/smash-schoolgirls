# 卓球部育成ゲーム：AI開発入力パック v1.0

**用途：Manus、Claude Code等へ、要件定義に加えて渡す開発用の入力一式。**

人物表反映版v1.0の要件定義書を原文のまま同梱。対象は高校生の卓球部を1年間育て、24名の恋愛・友達48系統と成績分岐を持つゲーム。このパック自体は完成ゲームではない。

## 使い方

1. **このパックのZIPを開発を依頼するAIへ添付する。** 外部AIが展開できない場合は、展開したファイルを読める作業領域へ渡す。特に原要件と補助資料を欠落させない。
2. **`prompts/00_start.md`の本文を依頼として渡す。** Manusでは`10_manus.md`、Claude Codeでは`11_claude_code.md`の追記を併用できる。開始プロンプトは別ファイルでも納品している。
3. 作業が中断した場合は**`prompts/20_continue.md`で継続**する。レビューを別AIへ頼む場合は`30_review.md`を使う。

依頼は、例えば「添付パックを展開してREADME.mdとprompts/00_start.mdを読み、その指示で開発してください」で始められる。AI側にファイル・シェル・Godot・ブラウザのどこまで使えるかを確認させる。チャットへ添付するだけで、実行環境や画像生成の権限が自動で追加されるわけではない。

Claude CodeのプロジェクトルートにはCLAUDE.mdとAGENTS.mdを置く。既存リポジトリに同名ファイルがある場合は、既存内容を上書きせず統合する。Manusのプロジェクト機能を利用する場合は、共通指示と参照ファイルを保持してそのプロジェクト内で作業する。利用する画面・機能の可否は当該環境で確認する。

## 何を追加したか

| 入力 | 役割 |
|---|---|
| 元要件定義書 | 30名・24対象・48系統・53関係・24奥義、年間、日次、試合、分岐の完成範囲。 |
| 補足判断 | 未指定事項を初期値で進める方針、追加質問が必要な範囲、原文の優先順位。 |
| 技術契約 | 推奨エンジン、責任分離、データ同期、再現性、成長・試合の初期算式。 |
| シナリオ制作ガイド | 口調案、イベントの入力例、成績別台詞、全48系統の制作と検証。 |
| 素材制作ガイド | 人物の同一性、必要な絵・音・字体、生成プロンプト、スマホでの見せ方。 |
| 計画・QA・引継ぎ | 実装順、段階のゲート、全要件と証拠、長時間作業の継続。 |
| JSONマスター | 人物30、学校6、関係53、ルート概要48、奥義24、成果基準24、FR35とAC39。 |
| 数値初期案 | 選手22名の能力、練習・戦型・CP等。新規に補った未調整の提案。 |
| 開始・継続・レビュー指示 | 大きな依頼を、完成範囲を維持して継続できるプロンプト。 |

## ファイル一覧

| ファイル | 用途 |
|---|---|
| `AGENTS.md` | 開発AI共通の短いルール。 |
| `CLAUDE.md` | Claude Codeで読む資料への入口。 |
| `docs/00_requirements.md` | 元要件定義書。内容は納品済みの原文と同一。 |
| `docs/01_execution_decisions.md` | 不足分析・初期判断・任意の追加入力・公式情報。 |
| `docs/02_technical_contract.md` | 技術設計と数値処理の初期契約。 |
| `docs/03_story_and_content_guide.md` | シナリオ、口調、イベント形式と短編サンプル。 |
| `docs/04_art_audio_guide.md` | 立ち絵・背景・音・フォント・生成指示。 |
| `docs/05_delivery_and_qa.md` | 実装計画、検証、引継ぎ。 |
| `data/README.md` | 初期データと完成状態の説明。 |
| `data/characters.json` | 全30名の設定・対象フラグ。 |
| `data/schools.json` | 自校とライバル5校。 |
| `data/relationships.json` | 全53関係。 |
| `data/routes.json` | 全48ルートの概要。本文は未執筆。 |
| `data/skills.json` | 24種の所有者・仮称・効果の方向。 |
| `data/result_profiles.json` | 24名の成績P1・P2の基準。 |
| `data/feature_traceability.json` | FR35件・AC39件と対応。 |
| `data/balance_defaults.json` | 選手22名・戦型14種・練習10種等の未検証の初期案。 |
| `prompts/00_start.md` | 共通の開発開始プロンプト。 |
| `prompts/10_manus.md` | Manus用の追記。 |
| `prompts/11_claude_code.md` | Claude Code用の追記。 |
| `prompts/12_claude_chat.md` | Claudeチャット等の実行環境を確認する指示。 |
| `prompts/20_continue.md` | セッションを継続する指示。 |
| `prompts/30_review.md` | 独立レビューの指示。 |
| `tools/validate_inputs.py` | 原文と初期JSONの整合検査。Python標準ライブラリのみ。 |
| `reports/input_validation.json` | 作成時に実行した入力検査。ゲームの検証結果ではない。 |
| `PACKAGE_MANIFEST.json` | 同梱ファイルの件数・サイズ・ハッシュ。 |

`docs/STATE.md`、TASKS.md、TRACEABILITY.md、DECISIONS.md、ENVIRONMENT.md、Godotプロジェクト、ゲーム用テスト等は、開発エージェントが実作業で作るファイル。中身のない進捗を実装済みと誤認させないため、本パックには完成品のふりをしたこれらのファイルを入れていない。

## 最初の検査

AIがパックのルートで次を実行する。

```bash
python3 tools/validate_inputs.py
```

このスクリプトは原要件のハッシュ、人物の氏名・読み、件数、ID参照、全ルートと奥義、成績原文とP2のP1依存、FR/ACを検査する。`validation: passed`は**入力資料が整合している**という意味であり、ゲームの完成や全ルートの実到達を証明しない。

## 今回提供しないものと扱い

全384件のイベント本文、48系統の完成最終章、完成イラスト・音源、Godot本体、export templates、過去のゲームZIP、GitHubや配信先の認証情報は含めていない。これらは開発先が実際の環境に応じて制作・取得・確認する。過去の会話に存在するという理由だけでファイルが使えるとは扱わない。

着手のための追加回答は必須にしない。過去プロジェクトや好みの画像があれば役立つが、なければ初期方針から進める。新たな費用・契約・公開が必要な箇所は、ユーザーがすでに許可している範囲に従う。

## 参考にした公式情報

- [Godot Web書出し](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)
- [Claude Codeのプロジェクト指示](https://code.claude.com/docs/en/memory)
- [Manus Projects](https://www.manus.im/features/projects)

確認日：2026-11-05。サービス・エンジンの仕様は使用時点の公式文書と実環境で確認する。

