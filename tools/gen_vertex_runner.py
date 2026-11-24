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
    ap.add_argument("--wave", type=int, required=True, choices=[1, 2, 3])
    ap.add_argument("--char")
    ap.add_argument("--event")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    _stub_openai()
    import gen_wave1 as base
    base.client = VertexClient()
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
