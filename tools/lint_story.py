#!/usr/bin/env python3
"""Validate manuscripts with the story compiler's grammar."""
import argparse

from build_story import parse_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    paths = parser.parse_args().paths
    events, errors, warnings, counts = parse_files(paths)
    for diagnostic in errors + warnings:
        print(diagnostic)
    for path, count in counts.items():
        print(f"{path}: {count} events")
    print(f"{len(events)} events, {len(errors)} errors, {len(warnings)} warnings")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
