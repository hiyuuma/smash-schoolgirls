#!/usr/bin/env python3
"""共通イベント com_01〜com_09 と end_normal の生成（Vertex Gemini レーン）。

アウトラインの根拠は docs/writer_brief.md「共通イベント」節と docs/story_bible.md の年表。
検証は tools/lint_story.py（エラー0必須）＋本文文字数の下限。
使い方: python3 tools/gen_common.py [--only com_01] [--force]
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import gen_vertex_runner as runner  # VertexClient を再利用

EVENTS = {
    "com_01": dict(
        title="4月1日　学生コーチ就任", bg="clubroom", bgm="daily", min_chars=800,
        outline="一毅が真琴先生と澪の推薦で女子卓球部の学生コーチに就任する日。部室で部員紹介（澪・めぐみ・琴子・桜・楓子）。初期目標は「夏の全国」。めぐみが「感覚で言われても分からない」と釘を刺す。桜は幼なじみとして見守る。楓子が記録帳を差し出し初日の印象を交わす。最後に team +3。",
        speakers="makoto, mio, megumi, kotoko, sakura, fuko",
    ),
    "com_02": dict(
        title="4月19日　夕凪との合同練習", bg="yunagi_gym", bgm="daily", min_chars=800,
        outline="夕凪高校の体育館での合同練習。茜（夕凪主将）と結衣に初めて会う。茜が一毅に気さくに話しかけ、練習試合を仕掛ける。茜・結衣と一毅の一対一の会話はここでは挨拶と短いやりとりに留める（個別の初会話は各 c1）。結衣は観察ノートを手に練習を見ている。最後に team +2。",
        speakers="akane, yui, mio, sakura, makoto",
    ),
    "com_03": dict(
        title="6月5日　県予選前夜", bg="classroom_evening", bgm="daily", min_chars=800,
        outline="夏季団体県予選の前夜。オーダー発表後のミーティング。緊張と期待が交錯する部室（教室）で、各々が明日の試合への思いを短く語る。澪の主将としての言葉、桜のエースとしての覚悟。最後に team +3。",
        speakers="mio, sakura, megumi, kotoko, fuko, makoto",
    ),
    "com_04": dict(
        title="7月27日　夏合宿初日", bg="camp", bgm="daily", min_chars=800,
        outline="海辺の合宿所での夏合宿初日。到着、部屋割り、初日の練習メニュー確認。夕凪は2日目に合同参加予定。合宿の目標を全員で共有する。最後に team +3。",
        speakers="mio, sakura, megumi, kotoko, fuko, makoto",
    ),
    "com_05": dict(
        title="8月31日　夏の振り返り", bg="clubroom", bgm="daily", min_chars=800,
        outline="夏の結果が確定した日。全国に行けたかどうかで表情は変わるが、ここでは結果そのものではなく、3年生にとって最後の夏だったことを全員で受け止める振り返りとして書く（結果分岐はゲーム側の演出に委ね、本文はどちらの結果でも破綻しない表現にする）。最後に team +2。",
        speakers="mio, sakura, megumi, kotoko, fuko",
    ),
    "com_06": dict(
        title="9月2日　新体制", bg="clubroom", bgm="daily", min_chars=800,
        outline="新体制の初日。3年生（澪・めぐみ・琴子）が引退し、新主将は千船ひより（2年）、副主将は魚崎つむぎ。桜はエースの番号を受け継ぐかどうか、すずとの競争が続く。引退する3年生からの短い言葉も入れる。最後に team +3。",
        speakers="hiyori, tsumugi, sakura, suzu, mio, megumi, kotoko",
    ),
    "com_07": dict(
        title="10月18日　文化祭", bg="classroom", bgm="daily", min_chars=800,
        outline="文化祭当日。卓球部は「スマッシュ体験」とミニ大会の出し物。ほのかが企画し、楓子がスピード測定を担当する。来場者でにぎわう教室で、部員たちのはしゃいだ様子と小さなハプニング。最後に team +3。",
        speakers="honoka, fuko, sakura, hiyori, tsumugi",
    ),
    "com_08": dict(
        title="1月25日　冬の翌日", bg="clubroom", bgm="daily", min_chars=800,
        outline="冬季交流大会の翌日。秋冬の歩みを振り返る部室。秋の新人戦と冬の大会を経て、新体制の部がどう変わったかを、ひより主将を中心に語る。本文は勝敗どちらでも破綻しない表現にする。最後に team +2。",
        speakers="hiyori, tsumugi, sakura, honoka, fuko",
    ),
    "com_09": dict(
        title="3月20日　送る会", bg="clubroom", bgm="daily", min_chars=800,
        outline="卒業式の週。3年生（澪・めぐみ・琴子）を送る会。後輩たちからの言葉と、3年生それぞれの短い挨拶。一毅のコーチとして一年を締める場面。最後に team +4。",
        speakers="mio, megumi, kotoko, hiyori, sakura, fuko, honoka",
    ),
    "end_normal": dict(
        title="3月下旬　それぞれの一年", bg="road_sunset", bgm="daily", min_chars=900,
        outline="ノーマルエンド。特定の誰かとの関係が結びきらなかった一年の結び。部全体と一毅自身の成長を振り返り、救いのある締めにする。誰のルートにも入らなかった場合の結末として、部員全員への感謝と次の一年への一歩で終える。team 効果は付けない。",
        speakers="mio, sakura, hiyori, makoto",
    ),
}

PROMPT = """# 共通イベント {eid} の執筆

タイトル: {title}
背景: {bg}（`bg {bg}` と書く）
BGM: {bgm}（`bgm {bgm}` と書く）
登場人物（話者ID）: {speakers}
本文の最低量: {min_chars}字（台詞と narr の本文合計）

## あらすじ
{outline}

## 形式（story DSL、既存イベントと同一）
- 1行目 `@event {eid}`、2行目 `title: {title}`、続けて `bgm` / `bg` の順。
- 立ち絵が必要な場面では `show <話者ID> normal center`（位置は left/center/right）を使い、退場は `hide <話者ID>`。
- 台詞の表情括弧 `話者(表情): 本文` が使えるのはヒロイン8名（sakura akane fuko yui mio megumi kotoko honoka）だけ。表情は normal smile sad worried shy focus。
- それ以外の話者（makoto suzu tsumugi hiyori 等）は必ず `話者: 本文` と書き、表情括弧を付けない（付けるとエラー）。`show 話者 normal center` の形は全員に使える。
- 呼称の固定: 澪は一毅を「高瀬くん」と呼び、自分の役職は「部長」ではなく「主将」。桜は一毅を「一毅」と呼ぶ幼なじみ。真琴先生は「一毅くん」。琴子は一毅を「一毅コーチ」と呼ぶことがある。
- 地の文は `narr: 本文`、主人公は `you: 本文`。
- 中盤に `choice` を1回入れ、選択肢は2〜3個。各選択肢は `> 表示文 => team +N; goto A` の形式で、ラベル `:A` `:B`（あれば `:C`）の短い分岐の後 `:MERGE` に合流させる。team は +2〜+4 の範囲（end_normal は選択肢に team を付けず bond all は使わない。end_normal では choice 自体を入れない）。
- 1行は54字以内を目安に、長い台詞は複数行に分ける。
- 全年齢向け。暴力・過度な恋愛描写は書かない。他校の固有名詞や既存設定と矛盾させない。
- 出力はイベント本文のみ。前置き・解説・コードフェンスは付けない。
"""


def lint_ok(text: str) -> tuple[bool, str]:
    tmp = ROOT / "data_src" / ".tmp_common.txt"
    tmp.write_text(text, encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools/lint_story.py"), str(tmp)],
                       capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    out = r.stdout + r.stderr
    errors = "\n".join(l for l in out.splitlines() if "ERROR" in l)[:1500]
    return (" 0 errors" in out or ", 0 errors" in out), errors or (out.strip().splitlines()[-1] if out.strip() else "")


def body_chars(text: str) -> int:
    total = 0
    for line in text.splitlines():
        m = re.match(r"^(?:narr|you|[a-z_]+(?:\([a-z]+\))?):\s*(.*)$", line)
        if m and not line.startswith("title:"):
            total += len(m.group(1))
    return total


def generate(eid: str, spec: dict, client) -> str:
    sys.path.insert(0, str(ROOT / "tools"))
    runner._stub_openai()
    import gen_wave1
    prompt = PROMPT.format(eid=eid, **spec)
    last = ""
    for attempt in range(1, 7):
        p = prompt + (f"\n\n## 前回のエラー（必ず直す）\n{last}\n" if last else "")
        resp = client.chat.completions.create(
            model="gemini-4-neon",
            messages=[{"role": "system", "content": gen_wave1.SYSTEM},
                      {"role": "user", "content": p}],
            max_completion_tokens=6144)
        raw = resp.choices[0].message.content or ""
        text = raw.strip()
        if text.startswith("```"):
            text = re.sub(r"^```[a-z]*\n|\n```$", "", text).strip()
        if not text.startswith(f"@event {eid}"):
            i = text.find(f"@event {eid}")
            if i >= 0:
                text = text[i:]
        ok, tail = lint_ok(text)
        bc = body_chars(text)
        if ok and bc >= spec["min_chars"]:
            return text + "\n"
        last = f"lint: {tail} / body chars: {bc} (need {spec['min_chars']}+)"
        print(f"  retry {attempt}: {last}", flush=True)
    raise SystemExit(f"FAILED {eid}: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    client = runner.VertexClient()
    ckpt_path = ROOT / "data_src" / ".common.json"
    done = {}
    if ckpt_path.exists():
        done = json.loads(ckpt_path.read_text(encoding="utf-8"))
    targets = [args.only] if args.only else list(EVENTS.keys())
    for eid in targets:
        if eid in done and not args.force:
            print(f"[{eid}] skip (checkpoint)", flush=True)
            continue
        print(f"[{eid}] ...", flush=True)
        done[eid] = generate(eid, EVENTS[eid], client)
        ckpt_path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{eid}] ok ({len(done[eid])} chars)", flush=True)
    if all(e in done for e in EVENTS):
        out = ROOT / "data_src" / "story_common.txt"
        out.write_text("\n".join(done[e].strip() for e in EVENTS) + "\n", encoding="utf-8")
        print(f"wrote {out}", flush=True)


if __name__ == "__main__":
    main()
