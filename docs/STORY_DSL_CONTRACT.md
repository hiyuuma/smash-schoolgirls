# スマッシュ・スクールガールズ Story DSL 実行契約

Phase 1a の現存原稿103件、`story_dsl.md` の卓球版記法、Godot のロード・再生処理を照合した仕様。旧作の `story-dsl.md` は受領資料として残す。原稿には `tools/lint_story.py` と `tools/build_story.py` が共有する以下の文法を適用する。

## 行と識別子

- UTF-8、1行1命令。行頭・末尾の空白を除き、空行と行頭 `#` のコメントを読み飛ばす。
- `@event ID` で開始。イベントIDとフラグIDは `[a-z0-9_]+`。イベントIDは入力全体で一意。
- `話者: 本文` または `話者(表情): 本文`。話者は `config/cast_full.json` の人物IDと `narr you announcer all unknown shiho`。`title: 本文` はタイトル表示。表情付き台詞はヒロイン8名で使用可能。
- 表情は `normal smile sad worried shy focus`。立ち絵の対象はヒロイン8名と `suzu tsumugi makoto`。後者の表情は `normal`。
- 本文では `=>`、`;`、`|` を予約する。リンターは台詞60字超と選択肢40字超を警告する。演出回数と素材配置は別途確認する。

## 演出

| 構文 | 再生 |
|---|---|
| `bg ID` | 背景を切り替える。IDは `gym_day gym_evening clubroom classroom classroom_evening road road_sunset community yunagi_gym camp camp_night arena black` |
| `cg ID` / `cgoff` | CGを表示／解除。IDは `cg_<ヒロインID>_<f/r/d>` |
| `bgm ID` | `daily practice intimate match match_close title` の再生、または `none` で停止 |
| `se ID` | `confirm cancel notify invalid hit point game team skill day`。スキップ中の再生は省く |
| `outfit ID uniform/sport` | ヒロインの衣装を選択。表示中なら現在の表情のまま差し替える。各イベントの初期衣装は `uniform` |
| `show ID 表情 [位置]` | 立ち絵表示。位置は `left center right`、省略時 `center` |
| `expr ID 表情` | 表示中の立ち絵の表情を切り替える。表情付き台詞も同じ処理 |
| `hide ID` / `hideall` | 立ち絵を非表示にする |
| `wait 秒` | 非負の整数または小数。スキップ中は省く |
| `shake` / `flash` | 画面を揺らす／光らせる。動きを控える設定で省く |
| `end` | イベント終了。命令列の末尾でも終了 |

ヒロインIDは `sakura akane fuko yui mio megumi kotoko honoka`。画像・音が未配置でも構文として受理する。

## 分岐と効果

- `:LABEL` は同一イベント内で一意のラベル（`[A-Z0-9_]+`）。`goto LABEL` はその位置へ移動。
- `if 条件 goto LABEL` は `bond ID>=N`、`trust ID>=N`、`team>=N`、`flag ID`、`!flag ID` を判定。数値は非負の整数または小数。参照ラベルは同一イベント内で定義する。
- `choice` に続けて `> 表示文 => 効果; 効果; goto LABEL` を2〜3行置く。効果列は空でもよい。選択後は効果を順に適用し、`goto` があればジャンプする。各選択肢のジャンプは最大1つ。
- 単独行または選択肢内の効果は `bond ID ±N`、`trust ID ±N`、`stat ID KEY ±N`、`fatigue ID ±N`、`team ±N`、`flag ID`。増減値は符号付き整数。絆・信頼はヒロイン8名、能力・疲労は汐風の選手12名が対象。
- 能力キーは `serve receive drive block cut finish footwork stamina tactics adapt focus calm`。旧作の能力条件や `scout` 効果は現行の `Game.check_cond` / `Game.apply_effect` の実行契約に含まれない。

## JSON と実行経路

`config/story.json` は `{"version":1,"events":{ID:{"ops":[...],"labels":{LABEL:命令番号}}}}`。命令番号は0始まり。引数のない命令は `[命令名]`、台詞は `["say",話者,表情または空文字,本文]`、タイトルは `["title",本文]`。分岐は `["goto",ラベル]` または `["if",条件配列,ラベル]`。効果は `["fx",効果配列]`、選択肢は `["choice",[{"text":表示文,"fx":[効果配列,...],"goto":ラベルまたは空文字},...]]`。フラグ条件の配列は `["flag",ID,否定するか]`。ほかの演出・条件・効果は命令名と構文順の引数で構成する。

`Game._ready()` が `events` を `Game.story` に展開する。画面は `host.game.story` を読み、`host.music`、`host.sfx`、`host.save.unlock_cg` を使う。画面の終了後に `Main.play_event` が既読を記録する。ボットは `StoryRunner` で同じ分岐・効果を実行し、CG ID を集計して既読を記録する。

- `python3 tools/lint_story.py data_src/story_*.txt`
- `python3 tools/build_story.py`
