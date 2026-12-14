"""Stop: source changed since the last verdict and no /verify ran. Main session only; blocks once per HEAD."""
import hashlib
import os
import tempfile
from pathlib import Path

from common import base_ref, emit, git, matches, project_config, project_root, read, run, verdict_sha, verdicts


def since(root):
    """Commit to diff from: the last verdict SHA, else the merge-base with origin/dev or origin/main."""
    for path in verdicts(root):
        sha = verdict_sha(read(path))
        if sha and git(root, "cat-file", "-t", sha) == "commit":
            return sha
    base = base_ref(root)
    return base and git(root, "merge-base", "HEAD", base)


def main(data):
    if data.get("stop_hook_active") or data.get("agent_type") or data.get("agent_id"):
        return
    root = project_root(data)
    source = project_config(root).get("source")
    start = source and since(root)
    if not start:
        return
    files = git(root, "diff", "--name-only", start).splitlines() + git(root, "ls-files", "--others", "--exclude-standard").splitlines()
    changed = [f for f in files if matches(f, source)]
    if not changed:
        return
    key = hashlib.sha1(f"{root}:{git(root, 'rev-parse', 'HEAD')}".encode()).hexdigest()[:16]
    marker = Path(os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir(), f"verify_reminder-{key}")
    if marker.exists():
        return
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.touch()
    emit({"decision": "block", "reason": f"Source changed since the last verdict ({', '.join(changed[:3])}). Run /verify or say why not."})


if __name__ == "__main__":
    run(main)
