#!/usr/bin/env python3
"""Run a bpy script against the Steam-installed Blender in background mode.

Usage:
    python blender_cli.py <script.py> [script args...]
    python blender_cli.py --blend scene.blend <script.py> [script args...]
    python blender_cli.py --version

The Blender executable is resolved in this order:
    1. --exe argument
    2. BLENDER_EXE environment variable
    3. Known Steam install locations
    4. blender on PATH
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

STEAM_CANDIDATES = (
    r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
    r"C:\Program Files\Steam\steamapps\common\Blender\blender.exe",
)


def find_blender(explicit: str | None) -> Path:
    if explicit:
        candidate = Path(explicit).expanduser()
        if candidate.is_dir():
            candidate = candidate / "blender.exe"
        if not candidate.is_file():
            raise SystemExit(f"Blender executable not found: {candidate}")
        return candidate

    env_exe = os.environ.get("BLENDER_EXE")
    if env_exe:
        return find_blender(env_exe)

    for candidate in STEAM_CANDIDATES:
        if Path(candidate).is_file():
            return Path(candidate)

    on_path = shutil.which("blender")
    if on_path:
        return Path(on_path)

    raise SystemExit(
        "Blender not found. Pass --exe <path>, set BLENDER_EXE, "
        "or install Blender via Steam."
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a bpy script with Blender in background mode."
    )
    parser.add_argument("script", type=Path, nargs="?", help="Path to the bpy script")
    parser.add_argument("--exe", help="Blender executable (or its directory)")
    parser.add_argument("--blend", type=Path, help=".blend file to open first")
    parser.add_argument(
        "--timeout", type=int, default=1800, help="Process timeout in seconds (default 1800)"
    )
    parser.add_argument("--version", action="store_true", help="Print Blender version and exit")

    args, script_args = parser.parse_known_args()
    exe = find_blender(args.exe)

    if args.version:
        result = subprocess.run(
            [str(exe), "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        print(result.stdout.strip())
        return result.returncode

    if args.script is None:
        parser.error("a script path is required (or use --version)")
    if not args.script.is_file():
        raise SystemExit(f"Script not found: {args.script}")
    if args.blend and not args.blend.is_file():
        raise SystemExit(f"Blend file not found: {args.blend}")

    command = [str(exe)]
    if args.blend:
        command.append(str(args.blend))
    command += ["--background", "--python", str(args.script.resolve())]
    if script_args:
        command += ["--", *script_args]

    print("Running:", " ".join(command), file=sys.stderr)
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=args.timeout,
        )
    except subprocess.TimeoutExpired:
        print(f"Blender timed out after {args.timeout}s", file=sys.stderr)
        return 124

    if result.stdout:
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
    if result.stderr:
        print(result.stderr, end="" if result.stderr.endswith("\n") else "\n", file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
