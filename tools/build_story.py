#!/usr/bin/env python3
"""Validate and compile data_src/story_*.txt into config/story.json."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = r"[a-z0-9_]+"
LABEL = r"[A-Z0-9_]+"
DELTA = r"[+-][0-9]+"
NUMBER = r"[0-9]+(?:\.[0-9]+)?"
HEROES = set("sakura akane fuko yui mio megumi kotoko honoka tsumugi rio hiyori chikane suzu koharu hinata nagisa kuyo mahiru iori mei yuzuha naho aoi renka".split())
SPRITES = HEROES | {"makoto"}
EXPRS = set("normal smile sad worried shy focus".split())
OUTFITS = {"uniform", "sport"}
POSITIONS = {"left", "center", "right"}
BACKGROUNDS = set("gym_day gym_evening clubroom classroom classroom_evening road road_sunset community yunagi_gym camp camp_night arena black".split())
MUSIC = set("daily practice intimate match match_close title none".split())
SOUNDS = set("confirm cancel notify invalid hit point game team skill day".split())
STATS = set("serve receive drive block cut finish footwork stamina tactics adapt focus calm".split())
PLAYERS = set("mio megumi kotoko sakura tsumugi rio hiyori chikane suzu koharu hinata nagisa".split())
SPECIAL_SPEAKERS = set("narr you title announcer all unknown shiho".split())


def effect(cmd):
    key, *args = cmd.split()
    if key == "goto" and len(args) == 1 and re.fullmatch(LABEL, args[0]):
        return [key, *args]
    if key == "flag" and len(args) == 1 and re.fullmatch(ID, args[0]):
        return [key, *args]
    if args and re.fullmatch(DELTA, args[-1]):
        target = args[:-1]
        valid = (
            (key in {"bond", "trust"} and len(target) == 1 and target[0] in HEROES)
            or (key == "fatigue" and len(target) == 1 and target[0] in PLAYERS)
            or (key == "stat" and len(target) == 2 and target[0] in PLAYERS and target[1] in STATS)
            or (key == "team" and not target)
        )
        if valid:
            return [key, *target, int(args[-1])]
    raise ValueError(f"invalid effect: {cmd}")


def condition(source):
    m = re.fullmatch(rf"(!?)flag ({ID})", source)
    if m:
        return ["flag", m[2], bool(m[1])]
    m = re.fullmatch(rf"(bond|trust) ({ID})\s*>=\s*({NUMBER})", source)
    if m and m[2] in HEROES:
        return [m[1], m[2], float(m[3])]
    m = re.fullmatch(rf"team\s*>=\s*({NUMBER})", source)
    if m:
        return ["team", float(m[1])]
    raise ValueError(f"invalid condition: {source}")


def operation(line, speakers, cg_ids):
    m = re.fullmatch(rf"({ID})(?:\(({ID})\))?:\s*(.+)", line)
    if m:
        who, expression, body = m.groups()
        if who not in speakers or (expression and (who not in HEROES or expression not in EXPRS)):
            raise ValueError(f"invalid speaker or expression: {who} {expression or ''}")
        if any(token in body for token in ("=>", ";", "|")):
            raise ValueError("reserved token in dialogue or title")
        return ["title", body] if who == "title" else ["say", who, expression or "", body]
    key, *args = line.split()
    cue_ids = {"bg": BACKGROUNDS, "cg": cg_ids, "bgm": MUSIC, "se": SOUNDS, "hide": SPRITES}
    if key in cue_ids and len(args) == 1 and args[0] in cue_ids[key]:
        return [key, *args]
    if key in {"end", "hideall", "cgoff", "shake", "flash"} and not args:
        return [key]
    if key == "wait" and len(args) == 1 and re.fullmatch(NUMBER, args[0]):
        return [key, float(args[0])]
    if key == "outfit" and len(args) == 2 and args[0] in HEROES and args[1] in OUTFITS:
        return [key, *args]
    if key in {"show", "expr"} and len(args) >= 2:
        who, expression = args[:2]
        if who in SPRITES and (expression == "normal" or (who in HEROES and expression in EXPRS)):
            if key == "expr" and len(args) == 2:
                return [key, *args]
            if key == "show" and (len(args) == 2 or (len(args) == 3 and args[2] in POSITIONS)):
                return [key, who, expression, args[2] if len(args) == 3 else "center"]
    if key == "if":
        m = re.fullmatch(rf"if\s+(.+)\s+goto\s+({LABEL})", line)
        if m:
            return ["if", condition(m[1]), m[2]]
    if key in {"bond", "trust", "stat", "team", "fatigue", "flag", "goto"}:
        fx = effect(line)
        return fx if key == "goto" else ["fx", fx]
    raise ValueError(f"invalid command: {line}")


def choice_option(line):
    caption, separator, commands = line[1:].partition("=>")
    if not separator or not caption.strip():
        raise ValueError("expected > text => effects")
    option = {"text": caption.strip(), "fx": [], "goto": ""}
    for command in filter(None, (part.strip() for part in commands.split(";"))):
        fx = effect(command)
        if fx[0] == "goto":
            if option["goto"]:
                raise ValueError("multiple goto commands in one option")
            option["goto"] = fx[1]
        else:
            option["fx"].append(fx)
    return option


def parse_files(paths):
    cast = json.loads((ROOT / "config/cast_full.json").read_text(encoding="utf-8"))
    speakers = SPECIAL_SPEAKERS | {entry["id"] for group in cast.values() for entry in group}
    cg_ids = {f"cg_{hero}_{route}" for hero in HEROES for route in ("f", "r", "d")}
    events, errors, warnings, counts = {}, [], [], {}
    for path in paths:
        event = None
        choice = None
        jumps = []
        count = 0

        def finish_choice():
            if choice is not None and len(choice[1]) not in (2, 3):
                errors.append(f"{path}:{choice[0]}: ERROR choice requires 2 or 3 options")

        def finish_event():
            if event is not None:
                if not event["ops"]:
                    errors.append(f"{path}:{event_line}: ERROR empty event")
                for origin, target in jumps:
                    if target not in event["labels"]:
                        errors.append(f"{path}:{origin}: ERROR undefined label {target}")

        for n, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            try:
                if line.startswith(">"):
                    if choice is None:
                        raise ValueError("option outside choice")
                    option = choice_option(line)
                    choice[1].append(option)
                    if len(option["text"]) > 40:
                        warnings.append(f"{path}:{n}: WARNING choice text exceeds 40 characters")
                    if option["goto"]:
                        jumps.append((n, option["goto"]))
                    continue
                finish_choice()
                choice = None
                if line.startswith("@"):
                    finish_event()
                    event, jumps = None, []
                    m = re.fullmatch(rf"@event\s+({ID})", line)
                    if not m:
                        raise ValueError("expected @event ID")
                    if m[1] in events:
                        raise ValueError(f"duplicate event {m[1]}")
                    event_line = n
                    event = events[m[1]] = {"ops": [], "labels": {}}
                    count += 1
                    continue
                if event is None:
                    raise ValueError("content before valid @event")
                if line.startswith(":"):
                    label = line[1:]
                    if not re.fullmatch(LABEL, label) or label in event["labels"]:
                        raise ValueError(f"invalid or duplicate label {label}")
                    event["labels"][label] = len(event["ops"])
                    continue
                if line == "choice":
                    options = []
                    choice = (n, options)
                    op = ["choice", options]
                else:
                    op = operation(line, speakers, cg_ids)
                if op[0] == "say" and len(op[-1]) > 60:
                    warnings.append(f"{path}:{n}: WARNING dialogue exceeds 60 characters")
                if op[0] in {"if", "goto"}:
                    jumps.append((n, op[-1]))
                event["ops"].append(op)
            except ValueError as exc:
                errors.append(f"{path}:{n}: ERROR {exc}")
        finish_choice()
        finish_event()
        if not count:
            errors.append(f"{path}: ERROR no events found")
        counts[path] = count
    return events, errors, warnings, counts


def main():
    paths = sorted((ROOT / "data_src").glob("story_*.txt"))
    if not paths:
        raise SystemExit("no story sources found")
    events, errors, _, _ = parse_files(paths)
    if errors:
        raise SystemExit("\n".join(errors))
    out = ROOT / "config/story.json"
    out.write_text(json.dumps({"version": 1, "events": events}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(events)} events, {sum(len(event['ops']) for event in events.values())} ops -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
