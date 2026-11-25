#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default=".env", type=Path)
    args = parser.parse_args()
    path = args.path
    if not path.exists():
        return 0
    mode = path.stat().st_mode & 0o777
    if mode != 0o600:
        print(f"{path}: mode is {mode:03o}; expected 0600", file=__import__("sys").stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
