# 第4波・第5波 人物設定／アウトライン作成ブリーフ（Gemini 4 Neon 担当）

作業ディレクトリ: ~/workspace/manus-table-tennis-slg/shiorally
成果物: tools/wave4_data.py と tools/wave5_data.py の2ファイル新規作成。

## 形式（厳密に倣うこと）
既存の tools/wave3_data.py と tools/wave2_data.py を読み、同名の構造で書く：
- CHARACTERS = { "<id>": {"voice": ..., "voice_ban": ..., "call": ..., "name": ..., "section": <人物設定の長文>, "cg": "cg_<id>"} }
- OUTLINES = { "<id>": { "<slot>": ("<日付>　<題>", "<背景ID>", "<要約>"), ... 28スロット } }
- スロットは c1,c2,c3,c4,s1,s2,c5,c6,msg1,msg2,msg3,msg4,msg5,msg6,r1,r2,r3,r4,revise,d1,end_r,f1,f2,f3,f4,end_f,end_open,end_true の28個すべて。
- 背景IDは wave3_data.py で使われている既存IDのみを使う（clubroom, gym_day, gym_evening, road_sunset, black など）。
- s2 の要約末尾には「最後に flag skill_<id>。」、c6 の要約末尾には「最後に flag g_<id>。」を含める（wave3 の流儀どおり）。
- r4 の要約には CG の場面を含める（cg_<id> が恋愛CG）。

## 対象
- 第4波: kuyo（藤城 九葉・花篝3年・主将・変化カット）, mahiru（白河 まひる・花篝1年・攻撃の新星）, iori（牧瀬 伊織・翠嶺2年・研究の中心）, mei（小鳥遊 芽依・翠嶺2年・ペンホルダー）
- 第5波: yuzuha（鳴瀬 柚羽・筑海2年・持久戦の主力）, naho（瀬戸 奈穂・筑海1年・左／前陣カウンター）, aoi（朝比奈 碧・星鳳2年・全国トップ級）, renka（蓮花・星鳳）

## 根拠資料（必ず読んで整合させること）
- config/cast_full.json の targets（各人の profile / skill_name / skill_desc / grade / school / role が正本）
- config/relationships_full.json（関係 r34〜r50 が第4・5波分。section 内で関係に触れる場合はこの内容と矛盾させない）
- docs/story_bible.md、docs/F：キャラクター完全版 実装計画.md のロスター表
- tools/wave3_data.py の section の書きぶり（外見・性格・課題・成長の軸・恋愛・友情・奥義・口調例3つ）

## 制約（F計画の共通制約）
- 全年齢。性的描写・キス・抱擁なし。身体接触は手をつなぐ、ハイタッチ、肩を軽く叩くまで。
- 3年生（九葉）は夏で引退。秋以降は OB・進路の関係として描く。
- 他校選手の試合・起用・声援を主人公が操作しない。全国出場や直接対決を関係の条件にしない。
- 主人公・高瀬一毅は他校選手のコーチではない。関わりは大会・合同練習・分析・交流を通じたものにし、各人の所属校の指導者と競合させない。
- 一毅への呼称は各人の性格に合わせて section と voice に明記する（既存キャラの例：汐風の後輩は「高瀬コーチ」、桜は「一毅」など）。

## 進め方
- wave4_data.py を先に書き、python3 -c "import sys; sys.path.insert(0,'tools'); import wave4_data; print(len(wave4_data.CHARACTERS), len(wave4_data.OUTLINES))" で 4, 4 を確認してから wave5_data.py に進む。
- 各 OUTLINES が28スロットそろっていることも len() で確認する。
- 終わったら2ファイルの行数と確認結果を簡潔に報告する。
