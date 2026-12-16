---
name: author
description: "The authoring workflow: brief, research and text, figures, interactive components, model, checks, then a draft saved through the project's MCP tools. Covers guides, blog posts and maps. Ends in a draft the operator publishes. When to use: Writing or changing published content: a guide, a blog post, a map, a figure or an interactive part of a guide. Not for code in the repository: that is /develop."
when_to_use: "Writing or changing published content: a guide, a blog post, a map, a figure or an interactive part of a guide. Not for code in the repository: that is /develop."
argument-hint: "[kind] [topic | draft id] [brief | text | visuals | model | check | save]"
allowed-tools: "Read, Grep, Glob, Write, Edit, Bash, Skill, Agent, ToolSearch, mcp__Composio__COMPOSIO_SEARCH_TOOLS, mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
effort: medium
user-invocable: true
disable-model-invocation: false
---
# Author

The main session runs this skill. The project gives the grammar: its content kinds, its MCP resources and tools, and a project agent `model-author`. Read the project `CLAUDE.md` first: it names the project agent and the skill that holds the MCP rules. No project grammar: write the text and the visuals, and stop before the model.

## 1. Find the piece

State lives in `docs/content/<slug>/`, unless the project `CLAUDE.md` names another folder: `brief.md`, `<slug>.md` (the text), `parts/` (figures and components), and the draft id in `brief.md`. A slug or draft id: resume at the first missing output. A stage argument runs that stage.

## 2. Stages

| Stage | Who | Output | Gate |
| --- | --- | --- | --- |
| brief | main session with the operator | `brief.md`: kind, slug, audience, outline, figures, interactive parts, sources to read | Operator accepts |
| text | `writer`, mode write | `<slug>.md` with sources and part requests | `my-voice` check |
| visuals | one `visual` per request, in one message | `parts/<file>.svg` or `.html` | Its own verifier and audit |
| preview | main session with the operator | each figure and page shown; uploads and store removals only on the operator's yes (Skill `article-structure` section 7) | Operator accepts |
| model | `model-author` (project agent) | the model, built from the project grammar | The project validator is clean |
| check | `writer`, mode edit; `model-author` validates again | findings fixed | Every check clean |
| save | `model-author` | a draft through the project MCP, its id in `brief.md` | Drafts only |
| publish | the operator, in the admin portal | the public page | The operator |

Which stages a kind needs is in the project grammar. A kind with no figures skips visuals. A guide also follows Skill `article-structure`.

## 3. Where the line is

- A part that runs as a self-contained component inside the page and is saved through the MCP: author it here.
- A part that needs repository code (a new block type, a runtime, a route, infrastructure): stop, and open it as a change in `/develop`. Link it when it ships.

## 4. Rules

- Never publish. Never overwrite a draft you did not create in this run.
- Every fact has a source. Never invent one.
- A Linear ticket is not needed for content.
- A failed check goes back to its agent once. Failed again: report to the operator with the finding.
