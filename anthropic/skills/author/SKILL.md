---
name: author
description: "Takes published content from brief to saved draft: research, text, SVG figures, interactive parts, model, check. Use when the user asks to write, draft, extend, correct, illustrate or restructure a guide, demo, blog post, article, slide presentation or map, to draw a figure, or to make an interactive figure, component or simulator, also when they do not name this skill or the site finops.how. Saves drafts through the Finops MCP server and never publishes. Not for code or repository docs (skill develop), and not for an email, ticket or message (skill my-voice)."
compatibility: "Designed for Claude Code. Requires the Finops MCP server with a key of scope draft, or code for interactive parts, Firecrawl for sources, a browser to check visuals, Python 3 for scripts/verify_svg.py, rtk, the plugins caveman and ponytail 5 or newer, and the skills my-voice and develop."
allowed-tools: "Read Grep Glob Bash(rtk --version) mcp__Finops_MCP__recfo_find_draft mcp__Finops_MCP__recfo_export_document_yaml mcp__Finops_MCP__recfo_verify_model mcp__Finops_MCP__recfo_query_finops_model mcp__Finops_MCP__recfo_list_media mcp__Finops_MCP__recfo_read_media mcp__claude_ai_Finops_MCP__recfo_find_draft mcp__claude_ai_Finops_MCP__recfo_export_document_yaml mcp__claude_ai_Finops_MCP__recfo_verify_model mcp__claude_ai_Finops_MCP__recfo_query_finops_model mcp__claude_ai_Finops_MCP__recfo_list_media mcp__claude_ai_Finops_MCP__recfo_read_media"
metadata:
  author: aolidev
  version: "1.0.0"
  repository: https://github.com/aolidev/aolidev-ai
---
# Author

Run every step in order. A change to an existing document that needs no new visual goes straight to "Change a document". Stop only where a step says **Stop**, or when you are blocked.

## Always on

These hold for the main session and for every subagent.

- **caveman**, level `ultracave`: every chat message and every subagent report. Never the content itself.
- **ponytail**, version 5 or newer, level `ultra`: the SVG, HTML, CSS and JavaScript of a visual.
- **rtk**: every shell command. Call tools by bare name.
- **my-voice**: all content, also labels in figures, tips and alt text.

They stay on at all times: in every step, every command, every skill that this one starts (`/code-review`, `/security-review`, `run`) and every agent, built-in agents included. Never turn one off, lower a level, or bypass rtk to save time. Use `rtk bypass <cmd>` only when an output is unusable.

**Gate.** Check all three before step 1, and again after a context summary: the session shows `CAVEMAN MODE ACTIVE` with `ultracave` and `PONYTAIL MODE ACTIVE` with `ultra`, and `rtk --version` answers. ponytail is off: load the skill `ponytail:ponytail` with level `ultra`. caveman is off: **Stop**, ask the user to type `/caveman ultra`. A tool is not installed: **Stop**, name it and give its install line from https://github.com/aolidev/aolidev-ai. Do not work without all three.

**Agents.** Put this section in the brief of every subagent. The first line of its report is `Modes: caveman <level>, ponytail <level>, rtk <version>`, read from its own context and from `rtk --version`. The line is missing or a level is wrong: do not accept the work, start the agent again with the tools on.

## Rules

1. Every fact, number and command has a primary source, read with Firecrawl. Never invent one and never write one from memory. Firecrawl does not work: stop and say so.
2. The Finops MCP server owns the model format, the figure rules and the design. Its rules win over the files in `references/`.
3. Save drafts only. Never publish. Never overwrite a draft or a media file that this run did not make, unless the user names it.
4. Content needs no code change: no branch, no commit, no pull request. All edits go through the Finops MCP server. Working files live in a temporary folder outside the repository. The site holds the only record.
5. A new interactive control is code, and so is each part that needs repository code. Build it with the skill `develop`: own branch from `dev`, test, pull request. Then use it here.

## Steps

1. **Brief.** Read `finops-how://authoring`, `finops-how://grammar/<type>` and `finops-how://guides`. For a guide, also read [references/article.md](references/article.md) and ask its questions in one message, each with a recommended answer. Write `brief.md`: kind, audience, outline, figures, interactive parts, sources. **Stop: the user accepts the brief.**
2. **Text.** Research, then write `<slug>.md`. It holds every sentence, number, name and code line, and a list of sources. Mark each visual with one line: `Figure: <file>.svg - <the one message>` or `Interactive: <file>.html - <what the reader does>`. Use an existing interactive control when one fits.
3. **Visuals.** Start one subagent per figure, all in one message, model `sonnet`. Give each its line, the section text around it, the section "Always on", and the file to read first: [references/figures.md](references/figures.md). A new interactive control goes through `develop` (rule 5), with [references/interactive.md](references/interactive.md) in its brief. Each writes only its own file. Check each result yourself in a browser, light and dark, and fix every issue you can. **Stop: show the visuals and the text, the user accepts.** The approval covers the upload and the draft.
4. **Model.** Upload the visuals with `recfo_upload_media` and fix each rule number it returns in `rules`. Build `model.yaml` from the text. Run `recfo_verify_model` on the whole file until it has no errors.
5. **Check.** Compare each number, name and command in the model with its source. Read the whole piece once more with `my-voice`.
6. **Save.** `recfo_create_draft`, then `recfo_put_document_model`. An existing document: save as in "Change a document". Give the user the draft id.

## Change a document

1. `recfo_find_draft`, then `recfo_export_document_yaml` for the current text, `seq` and `liveVersionId`.
2. Make the edit. Rules 1 to 3 and `my-voice` hold. Run `recfo_verify_model` on the whole text.
3. **Stop: show the change, the user accepts.** Then save: `recfo_patch_item` or `recfo_put_item` for one item, `recfo_put_document_model` for more.

Tell the user what is left to do: accept the interactive code when the draft is held, and publish. Both happen in admin.

A Finops MCP tool that is missing is outside the scope of the key. Interactive parts need a key with the `code` scope. Say it at the brief, not at the end.
