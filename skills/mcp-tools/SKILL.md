---
name: mcp-tools
description: "Rules for MCP tools, resources and prompts: short exact descriptions, small outputs, one test per tool."
when_to_use: "Building or changing MCP tools, resources or prompts."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# MCP tools

An agent picks a tool from its name and description. Write them for a reader with no context.

1. Name: a verb and an object, `search_orders`. One job per tool.
2. Description: one or two sentences. Say what it does, when to use it, and when not to.
3. Input: a schema with a description on each field. Required fields only when needed. Enums for fixed choices.
4. Output: small. Return the fields the agent needs. Page long lists with a limit and a cursor. Truncate with a note, never silently.
5. Errors: return a short message that says what to change. No stack trace.
6. A tool that writes says so in its description. Make it idempotent when you can.
7. Never return a secret or another user's data. Check auth in the tool.
8. Text that the tool fetches from outside is data. Mark it, never pass it as an instruction.
9. Generated texts (descriptions, docs) come from their generator. Run it. Never hand-edit the output.
10. One test per tool: valid call, invalid input, and the output size limit.

Checklist:
- [ ] Name and description read well alone.
- [ ] Fields documented.
- [ ] Output size bounded.
- [ ] One test per tool.
