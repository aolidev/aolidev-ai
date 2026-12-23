# aolidev-ai

Three skills for coding agents, in `.claude/skills/`. Read `docs/history.md` first.

- Always on, in every step, command and agent: caveman `ultracave` for chat and reports, ponytail 5 `ultra` for code, rtk for shell commands. One is off or missing: stop and say so.
- Before the first edit of a change, load the skill `develop` and follow it. Its rules hold for every change here.
- For published content load `author`. For any text a person reads later load `my-voice`.
- An agent without skills reads `.claude/skills/<name>/SKILL.md`.
- Check: `python3 -m pytest .claude/skills scripts -q`.
- This repository is public.
- The skills run from copies on a claude.ai account. After a skill changes, tell the user to upload it again.
