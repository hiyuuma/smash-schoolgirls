#!/usr/bin/env python3
"""gen_wave*.py の生成先を OpenCode Go（OpenAI互換）に差し替えるランナー。

使い方:
  python3 tools/gen_go_runner.py --wave 5 --char renka --model glm-5.3
環境変数 GO_MODEL でもモデル指定可。認証は ~/.local/share/opencode/auth.json の
opencode-go キーを使う（値はログに出さない）。
チェックポイントは gen_wave1.py 側の仕組み（data_src/.waveN_<char>.json）をそのまま使う。
2026-11-25 の Vertex AI 停止（ユーザー指示）を受けて作成。Vertex は使わない。
"""
import argparse
import json
import urllib.error
import urllib.request
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import uuid as _uuid
_SESSION_ID = str(_uuid.uuid4())
ENDPOINT = "https://opencode.ai/zen/go/v1/chat/completions"
AUTH_PATH = Path.home() / ".local/share/opencode/auth.json"
MODEL = __import__("os").environ.get("GO_MODEL", "glm-5.3")


def _api_key() -> str:
    data = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
    return data["opencode-go"]["key"]


class _Completions:
    def create(self, model=None, messages=None, max_completion_tokens=8192, **kw):
        payload = {
            "model": MODEL,
            "messages": messages or [],
            "max_tokens": max(int(max_completion_tokens), 8192),
        }
        # 推論系モデルは既定で completion を全部 reasoning に食い本文が空になる。
        # glm / deepseek は thinking 無効化で通常生成になる（実測: glm-5.3）。
        if MODEL.startswith(("glm", "deepseek", "kimi")):
            payload["thinking"] = {"type": "disabled"}
        req = urllib.request.Request(
            ENDPOINT,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + _api_key(),
                "Content-Type": "application/json",
                # Go のゲートウェイはセッションIDヘッダーが必須（無いと MissingSessionID）。
                "x-opencode-session": _SESSION_ID,
                # urllib の既定UAは Cloudflare に 1010 で弾かれる。
                "User-Agent": "opencode/1.0 (linux)",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            raise RuntimeError(f"go endpoint HTTP {e.code}: {detail}") from e
        usage = body.get("usage") or {}
        print(f"  [go:{MODEL}] usage prompt={usage.get('prompt_tokens')} completion={usage.get('completion_tokens')}", file=sys.stderr, flush=True)
        content = body["choices"][0]["message"].get("content") or ""
        msg = SimpleNamespace(content=content)
        choice = SimpleNamespace(message=msg)
        return SimpleNamespace(choices=[choice])


class _Chat:
    completions = _Completions()


class GoClient:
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
    ap.add_argument("--model", help="OpenCode Go model id (overrides GO_MODEL env)")
    args = ap.parse_args()
    if args.model:
        globals()["MODEL"] = args.model

    _stub_openai()
    import gen_wave1 as base
    base.client = GoClient()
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
