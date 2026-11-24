# アート・音声・フォントの制作手順

## 1. キャラクター立ち絵（10人・表情4種の実績）
1. 設定資料（`story_bible`）に**外見の固定要素**（髪型・髪色・瞳・ヘアピン・ユニフォーム色）を必ず書く。画像プロンプトはここから英語でそのまま起こす。
2. `generate_image`（`transparent_background` を明示。透過が必要なら model=`gpt-image-2.5` と `.png`）で、**基本立ち絵 `{id}_normal.png` を 2:3 縦、バストアップ〜膝上**で生成。1回 5 枚まで同時に呼べる。キャラ全員の画風を揃えるため、2人目以降は1人目の画像を `references` に渡す。
3. 表情差分（`smile` / `worried` / `determined`）は `generate_image_variation` に**基本立ち絵を入力**して「顔の表情だけ変更、他は完全に同一」と指示する。主要キャラ以外（ライバル校の主将など）は 2 種で足りる。
4. 全員分を **コンタクトシート**（PILで並べた1枚）で見て、髪色・髪型・ユニフォームのズレを確認。ズレた差分だけ再生成する（実績: 約 1/4 は再生成が必要だった）。
5. `scripts/process_art.py`: `~/art_src/` の PNG を 768x1152 WebP(q88, alpha) に変換し、立ち絵の上部から正方形に切って `{id}_face.webp`（256px の顔アイコン）を作る。背景・CG は 1600x900 WebP(q84)。
6. 変換後は Godot の import 設定を **lossy** にしてサイズを抑える（`.import` の `compress/mode=1`）。

## 2. 背景・イベントCG
- 背景 13 種（校門・教室・部室・体育館昼/夕・屋上・河川敷・大会会場・合宿・文化祭・神社・職員室・暗転）、CG 5 種（円陣・花火・優勝・敗戦後・卒業式）、タイトル背景 1 枚。16:9。
- **人物を入れない背景**にする（立ち絵と重ねるため）。CG は人物が入るが顔のアップは避け、既存キャラの特徴（髪色）を列挙して整合させる。
- 生成物は `story.json` から参照される ID と一致させる（`lint_story.py` の `BGS/CGS` と同期）。

## 3. 日本語フォント（必須）
Godot テンプレのフォントは簡体字中心で、かな・常用漢字が欠ける。
1. `NotoSansJP.ttf`（google/fonts の OFL）を取得し、`scripts/subset_jp_font.py` で **JIS X 0208 全域 + 記号**に絞った woff2（約 2MB）を作る。
2. `assets/fonts/` に置き、`templates/fonts/noto_sans_jp_{regular,medium,bold}.tres`（FontVariation, wght 400/500/700）を配置。
3. テンプレ側 `assets/template/fonts/ui_*.tres` と `display/*.tres` の `fallbacks` 先頭に JP フォントを差し込む（SC フォントの前）。`include_filter` に `assets/fonts/*-OFL.txt` を追加。
4. `scripts/check_glyphs.py` で、台本・スクリプト・ローカライズ中の非ASCII文字が全てフォントに含まれるか検査する。**①②など丸数字は未収録**なので数字に置換する。
5. 文字列は `autoload/i18n.gd`（ja のみ）経由。`localization/ja.json` にカタログを置く。

## 4. BGM / SE
- BGM: 事前に `music-prompter` スキルを読む。title（明るい青春）/ home（穏やかな日常）/ match（熱い）/ story（ピアノの感動）の 4 本。ffmpeg で mp3 化し `assets/audio/`。
- SE は手続き生成（`sfx_bank.gd`）。素材ファイルを増やさず容量を抑える。

## 5. 共有メタデータ
- `assets/share/og.png`（1200x630）: `generate_image` で、タイトル用ロゴ文字を**画像内に直接描かせる**（references に背景・主要3人）。綴りを確認し、修正は 2 回まで。生成後に 1200x630 へトリミング。
- `assets/share/favicon.png`（256px）と `config/icon` は同じ画像。
- `game-sharing.json`（title / description / defaultCaptions / assets）を書き、`webdev.config POST game/sharing/prepare {}`。
- ロード画面は `scripts/localize_loading.py assets/backgrounds/title_bg.webp` で、背景差し替え＋日本語化。`boot_splash/show_image=false` とし、`bg_color` をロード画面の暗色に合わせる。
