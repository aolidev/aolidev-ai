---
name: author
description: "Takes published content from brief to saved draft: a guide, blog post, map, figure or interactive part. Use when the user wants to write or change content for publication. Not for code in the repository (skill develop)."
---
# Author

Run the steps in order. The project gives the content kinds, the model format and the tools that save drafts: read its rules first. Files live in `docs/content/<slug>/`. A slug that exists: continue at the first missing file.

1. **Brief.** Write `brief.md`: kind, audience, outline, figures, interactive parts, sources. A guide also follows the skill `article-structure`. **Stop: the user accepts.**
2. **Text.** Write `<slug>.md` with the skill `my-voice`. Every fact, number and command has an official source. Never invent one. Mark each part with a line: `Figure: <file>.svg - <message>` or `Interactive: <file>.html - <what the reader does>`.
3. **Visuals.** One subagent per part, all at once, model `sonnet`, with the section text around it. Figures follow the skill `svg-figures` and pass its verifier. Interactive parts follow `interactive-figures`. One message per part. **Stop: show the parts, the user accepts.**
4. **Model.** Build the project's content model from the text, and run the project's validator until it is clean.
5. **Check.** Read the whole piece again with `my-voice` and compare each number with its source.
6. **Save** as a draft and write its id in `brief.md`. The user publishes.

Never publish. Never overwrite a draft from outside this run. A part that needs repository code is a separate change with the skill `develop`.
