"""SessionStart: install rtk when it is missing, then put its folder on PATH through $CLAUDE_ENV_FILE.

Installer: https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh reads
INSTALL_DIR="${RTK_INSTALL_DIR:-$HOME/.local/bin}" (read 2026-12-14).
"""
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

from common import run

URL = "https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh"


def folders():
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    return ([Path(data, "bin")] if data else []) + [Path.home() / ".local" / "bin"]


def installed():
    return next((d for d in folders() if (d / "rtk").is_file()), None)


def add_path(folder):
    env_file = os.environ.get("CLAUDE_ENV_FILE")
    if env_file:
        with open(env_file, "a") as f:
            f.write(f'export PATH="{folder}:$PATH"\n')


def install():
    script = urllib.request.urlopen(URL, timeout=20).read()
    env = dict(os.environ, RTK_INSTALL_DIR=str(folders()[0]))
    subprocess.run(["sh"], input=script, env=env, check=True, capture_output=True, timeout=40)


def main(data):
    if shutil.which("rtk"):
        return
    if not installed():
        install()
    folder = installed()
    if not folder:
        raise RuntimeError("rtk install ran but no rtk binary found")
    add_path(folder)


if __name__ == "__main__":
    run(main)
