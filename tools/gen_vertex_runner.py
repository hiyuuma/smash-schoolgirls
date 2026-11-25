#!/usr/bin/env python3
"""gen_wave*.py の生成先を Vertex AI Gemini に差し替えるランナー。

使い方:
  python3 tools/gen_vertex_runner.py --wave 1 --char mio            # 第1波の1人分28本
  python3 tools/gen_vertex_runner.py --wave 1 --char mio --event mio_c1
  python3 tools/gen_vertex_runner.py --wave 2 --all
環境変数 VERTEX_MODEL でモデル切替（既定 gemini-4-neon）。
チェックポイントは gen_wave1.py 側の仕組み（data_src/.waveN_<char>.json）をそのまま使う。
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

HELPER = Path.home() / "workspace/custom-connectors/custom.vertex-gemini/bin/vertex_gemini.py"
MODEL = __import__("os").environ.get("VERTEX_MODEL", "gemini-4-neon")


class _Completions:
    def create(self, model=None, messages=None, max_completion_tokens=8192, **kw):
        system = ""
        user = ""
        for m in messages or []:
            if m.get("role") == "system":
                system = m.get("content", "")
            else:
                user = m.get("content", "")
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "system.txt"
            pp = Path(td) / "prompt.txt"
            sp.write_text(system, encoding="utf-8")
            pp.write_text(user, encoding="utf-8")
            cmd = [
                sys.executable, str(HELPER), "generate",
                "--model", MODEL,
                "--system-file", str(sp),
                "--prompt-file", str(pp),
                "--max-output", str(max(int(max_completion_tokens), 8192)),
                "--thinking", "medium",
            ]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            raise RuntimeError(f"vertex_gemini failed: {r.stderr[-800:]}")
        content = r.stdout
        msg = SimpleNamespace(content=content)
        choice = SimpleNamespace(message=msg)
        return SimpleNamespace(choices=[choice])


class _Chat:
    completions = _Completions()


class VertexClient:
    chat = _Chat()


def _stub_openai():
    """gen_wave1 は import 時に openai を要求するが、実呼び出しは Vertex シムに差し替えるためスタブで足りる。"""
    import types
    mod = types.ModuleType("openai")

    class _Dummy:
        def __init__(self, *a, **k):
            pass

    mod.OpenAI = _Dummy
    sys.modules.setdefault("openai", mod)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", type=int, required=True, choices=[0, 1, 2, 3, 4, 5])
    ap.add_argument("--char")
    ap.add_argument("--event")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    _stub_openai()
    import gen_wave1 as base
    base.client = VertexClient()
    # gen_wave1 の SPEAKER_IDS は第4・5波の話者を含まず、body_chars が本人の台詞を
    # 数えないため msg 等が恒常的に「too short」になる。全話者を補う。
    base.SPEAKER_IDS.update({
        "sakura", "akane", "fuko", "yui", "mio", "megumi", "kotoko", "honoka",
        "tsumugi", "rio", "hiyori", "chikane", "suzu", "koharu", "hinata", "nagisa",
        "kuyo", "mahiru", "iori", "mei", "yuzuha", "naho", "aoi", "renka",
        "makoto", "takumi", "yoshino", "shiho", "soichiro",
    })
    if args.wave == 0:
        import yui_data
        base.WAVE_TAG = "yui"
        base.CHARACTERS.update(yui_data.CHARACTERS)
        base.OUTLINES.update(yui_data.OUTLINES)
        # E工程の既存19本はE当時の検証を通した正本。wave1の検証規則（msgにchoice不可等）
        # とは流儀が違うため、既存スロットだけ検証を素通しし、新規9本は通常検証する。
        _preexisting = {"c1", "c2", "c3", "c4", "c5", "c6", "s1", "s2",
                        "msg1", "msg2", "msg3", "msg4", "msg5", "msg6",
                        "f1", "f2", "f3", "f4", "end_f"}
        _orig_validate = base.validate_event

        def _validate(text, char_id, slot):
            if char_id == "yui" and slot in _preexisting:
                return True, ""
            return _orig_validate(text, char_id, slot)

        base.validate_event = _validate
    if args.wave in (2, 3, 4, 5):
        # 第2波以降は選択肢に bond 効果が無いイベントが検証を通ってしまった実績があるため、
        # choice 必須スロットでは bond <char> の効果行を必須にする。
        _orig_validate2 = base.validate_event

        def _validate2(text, char_id, slot):
            ok, report = _orig_validate2(text, char_id, slot)
            if ok and slot in base.CHOICE_SLOTS and f"bond {char_id}" not in text:
                return False, f"missing bond effect for {char_id} in choice options"
            return ok, report

        base.validate_event = _validate2
        # 第4・5波の寡黙なキャラは msg が下限280字に届かず全リトライ失敗した実績があるため、
        # msg スロットのプロンプトに分量の厳守を追記する。
        if args.wave in (4, 5):
            _orig_prompt = base.build_prompt

            def _prompt(char_id, slot, history="", tail=""):
                text = _orig_prompt(char_id, slot, history, tail)
                if slot.startswith("msg"):
                    text += "\n\n## 分量の厳守（msg）\n- 本文は必ず280字以上、14〜16行で書く。短い台詞の人物でも、地の文・間の描写・一毅の受け答えで分量を満たすこと。短文で終えない。\n"
                return text

            base.build_prompt = _prompt
    if args.wave == 2:
        import wave2_data
        base.WAVE_TAG = "wave2"
        base.CHARACTERS.update(wave2_data.CHARACTERS)
        base.OUTLINES.update(wave2_data.OUTLINES)
    elif args.wave == 3:
        import wave3_data
        base.WAVE_TAG = "wave3"
        base.CHARACTERS.update(wave3_data.CHARACTERS)
        base.OUTLINES.update(wave3_data.OUTLINES)
    elif args.wave == 4:
        import wave4_data
        base.WAVE_TAG = "wave4"
        base.CHARACTERS.update(wave4_data.CHARACTERS)
        base.OUTLINES.update(wave4_data.OUTLINES)
    elif args.wave == 5:
        import wave5_data
        base.WAVE_TAG = "wave5"
        base.CHARACTERS.update(wave5_data.CHARACTERS)
        base.OUTLINES.update(wave5_data.OUTLINES)

    if args.event:
        char = args.char or args.event.rsplit("_", 1)[0]
        slot = args.event.rsplit("_", 1)[1] if "_" in args.event else args.event
        # gen_wave1 の --event は "<char>_<slot>" 形式を event id として受ける
        sys.argv = ["gen_wave1", "--char", char, "--event", args.event]
    elif args.all:
        sys.argv = ["gen_wave1", "--all"]
    elif args.char:
        sys.argv = ["gen_wave1", "--char", args.char]
    else:
        ap.error("--char, --event or --all is required")
    base.main()


if __name__ == "__main__":
    main()
