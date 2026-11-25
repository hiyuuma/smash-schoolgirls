# 第4波・第5波 ゲーム側統合ブリーフ（Devin SWE-2 medium 担当）

作業ディレクトリ: ~/workspace/manus-table-tennis-slg/shiorally
最初に docs/AGENTS.md（house rules）と docs/STORY_DSL_CONTRACT.md を読むこと。前回の docs/INTEGRATION_WAVE23_BRIEF.md と REPORT も参照すること（同じ進め方）。

## 前提（完了済み）
- 第4波（kuyo, mahiru, iori, mei）と第5波（yuzuha, naho, aoi, renka）のシナリオ各28本は生成済みで data_src/story_*.txt にある。第4波と第5波の前半7人は Vertex Gemini 4 Neon、蓮花（renka）は OpenCode Go の GLM-5.3 で生成（2026-11-25 のレーン切替による）。
- config/story.json は再生成済み：全682イベント、lint 0エラー0警告（統合着手前に司令塔が確認する）。
- Godot: ~/.local/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64

## 作業
1. scripts/data/cast.gd の HEROINES に第4波・第5波の8人を追加し24人（完全版）にする。ALL_TARGETS の並び（波順）に合わせる。
2. config/cast_full.json の targets に8人の完全なエントリがあるか、既存16人とフィールドを比較して確認する。不足（プロフィール、奥義、学校・学年など）があれば tools/wave4_data.py / tools/wave5_data.py の CHARACTERS と docs/story_bible.md から補う。data を正とし、生成物は再生成可能な形に保つこと。
3. HEROINES を参照する全箇所（解放・選択UI・図鑑・availability・雑談・夜連絡など）が24人で正しく動くことを確認し、必要なら直す。
4. 新規8人の立ち絵ファイルは未制作（別工程）。既存の欠落時フォールバックに従い、show/expr/ポートレート表示で実行時エラーが出ないようにする。顔アイコン未制作キャラのUI表示も既存フォールバックに合わせる。
5. tests/bot_year.gd の configs に新規8人×（r, f）の16構成を追加し、全48構成を実行する。r は TRUE END 到達、f は友情END到達が合格条件。届かない構成があれば原因を特定して直す（シナリオ本文の改変はしない。ゲーム側の条件・数値で解決できない場合は本文の問題として報告に明記する）。
6. tools/test_f0.gd と tools/test_e.gd を実行し合格を確認する（期待値が16人前提なら24人に更新）。通常起動（タイトル到達）で SCRIPT ERROR / ERROR が0件であること。
7. 節目ごとに git commit する（VM再起動でセッションが切れる前提）。コミットメッセージは英語で簡潔に。
8. 完了したら docs/INTEGRATION_WAVE45_REPORT.md に、実装済み・検証済み・未検証・未制作を分けて報告を書く。原要件の削減で未実装を隠さない。

## 禁止事項
- シナリオ本文（data_src/story_*.txt、config/story.json のイベント内容）の改変。
- 公開・ビルドの配布行為。
- 対象人数・系統数などの原要件の削減。
- Vertex AI（GCP）の利用いっさい（ユーザーの停止指示中）。
