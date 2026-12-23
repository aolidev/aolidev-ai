# aolidev-ai

Skills and agents for Claude Code (`anthropic/`, linked as `.claude`) and Google Antigravity (`gemini/`, linked as `.agents`). Read `docs/history.md` first.

- Always on, in every step, command and agent: caveman `ultracave` for chat and reports, ponytail 5 `ultra` for code, rtk for shell commands. One is off or missing: stop and say so.
- Before the first edit of a change, load the skill `develop` and follow it. Its rules hold for every change here.
- For published content load `author`. For any text a person reads later load `my-voice`. A pull request description is the exception: 1 to 3 lines in `ultracave`.
- An agent without skills reads `anthropic/skills/<name>/SKILL.md`.
- Change a skill or an agent in both folders. Only tool names, models and commands may differ.
- Check: `python3 -m pytest .claude/skills scripts -q`.
- This repository is public.
- The skills run from the user's claude.ai account. After a skill changes, tell the user to upload it again (`README.md`, "Claude: skills").
