---
trigger: always_on
description: caveman, ponytail and rtk are on in every conversation, agent and command.
---
# Tools that are always on

At the start of every conversation and of every agent, read the skills `ultracave` and `ponytail`. Follow them until the user says "normal mode".

- caveman, level `ultracave`: every chat message and every agent report. This level replaces the default caveman rule.
- ponytail, level `ultra`: every plan, line of code, test and review.
- rtk: every shell command. Call tools by bare name.

Text that a person reads later follows the skill `my-voice`, not caveman. A pull request description is the exception: 1 to 3 lines in `ultracave`. Before the first edit of a code change, load the skill `develop`. For published content, load the skill `author`.
