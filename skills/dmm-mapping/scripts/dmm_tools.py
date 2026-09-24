#!/usr/bin/env python3
"""Find and run the SpacemanDMM tools (dmm-tools, dreamchecker).

Lookup order for the folder that holds the binaries:
  1. DMM_TOOLS: path to dmm-tools(.exe), or to the folder that holds it.
  2. <kit>/tools/bin/, where the kit installer downloads them. The kit is
     VOIDCREW_KIT, or the folder three levels above this script.
  3. ~/code/tg-tools/bin/ (older shared location some machines still use).
  4. PATH.

Usage (from the game checkout's root):
  python dmm_tools.py minimap _maps/path/to/map.dmm   run dmm-tools with these args
  python dmm_tools.py --dreamchecker [args...]         run dreamchecker instead
  python dmm_tools.py --which                          print what would run
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

EXE = ".exe" if os.name == "nt" else ""


def candidate_dirs():
    env = os.environ.get("DMM_TOOLS")
    if env:
        p = Path(env).expanduser()
        yield p.parent if p.is_file() else p
    kit = os.environ.get("VOIDCREW_KIT")
    if kit:
        yield Path(kit) / "tools" / "bin"
    # scripts/ -> dmm-mapping/ -> skills/ -> kit root (resolve() follows junctions)
    yield Path(__file__).resolve().parents[3] / "tools" / "bin"
    yield Path.home() / "code" / "tg-tools" / "bin"


def find(tool):
    name = tool + EXE
    for d in candidate_dirs():
        exe = d / name
        if exe.is_file():
            return str(exe)
    return shutil.which(tool)


def main(argv):
    if argv[:1] == ["--which"]:
        for tool in ("dmm-tools", "dreamchecker"):
            print(f"{tool}: {find(tool) or 'NOT FOUND'}")
        return 0
    tool = "dmm-tools"
    if argv[:1] == ["--dreamchecker"]:
        tool, argv = "dreamchecker", argv[1:]
    exe = find(tool)
    if not exe:
        sys.stderr.write(
            f"{tool} not found. Re-run the Voidcrew AI kit's install.ps1, or set DMM_TOOLS "
            "to the path of dmm-tools.exe (see the dmm-mapping skill's Tool setup).\n"
        )
        return 127
    return subprocess.call([exe, *argv])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
