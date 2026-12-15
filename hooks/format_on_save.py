"""PostToolUse Edit/Write: run the project format, then lint, on the saved file. Lint errors go back with exit 2."""
import shlex
import subprocess
import time
import sys
from pathlib import Path

from common import file_root, project_config, run


DEADLINE = time.monotonic() + 27  # format and lint share the 30 s hook timeout


def sh(command, file, root):
    line = command.replace("{file}", shlex.quote(file))
    return subprocess.run(line, shell=True, cwd=root, capture_output=True, text=True,
                          timeout=max(1, DEADLINE - time.monotonic()))


def main(data):
    file = (data.get("tool_input") or {}).get("file_path")
    if not file:
        return
    root, rel = file_root(data, file)
    config = project_config(root)
    if not rel or not Path(root, rel).is_file():
        return
    file = str(Path(root, rel))
    if config.get("format"):
        sh(config["format"], file, root)
    if config.get("lint"):
        done = sh(config["lint"], file, root)
        if done.returncode:
            tail = "\n".join((done.stdout + done.stderr).strip().splitlines()[-30:])
            print(f"format_on_save: lint failed on {file}:\n{tail}", file=sys.stderr)
            sys.exit(2)


if __name__ == "__main__":
    run(main)
