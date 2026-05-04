# AI Tool Conversations

The take-home assignment asked for "copies of the conversations with AI
tools" alongside the code submission. This folder holds them.

## Files

| File | Tool | Scope |
| --- | --- | --- |
| [`01-cursor-session.md`](./01-cursor-session.md) | Cursor IDE — Claude Opus 4.7 | The full session: research, plan drafting, plan critique, implementation, QA pass, commit splitting, PR creation. ~14 user turns, ~262 assistant turns, ~292 tool calls. |

## What was kept

- **Every user message**, with Cursor's auto-injected wrapper tags
  (`<timestamp>`, `<external_links>`, `<open_and_recently_viewed_files>`,
  workspace-rules block, etc.) stripped. The remaining text is what I
  actually typed.
- **Every assistant message** verbatim. The model interleaves
  analytical narration ("the user is asking...") with the
  user-facing reply in the same turn — both are kept, because the
  reasoning is what an AI-Engineer interview actually wants to see.
- **A one-line summary of every tool call** (`→ Shell — describe job:
  <command>`, `→ Read <path>`, etc.) so the flow of work is
  reconstructable without 100 KB of file dumps.

## What was dropped

- Cursor's own system prompt (proprietary to the IDE, not mine to
  publish).
- The `c:\Repos\EnderTuring` workspace's `.cursor/rules/*.mdc` and
  `AGENTS.md`, which Cursor injected as "always-applied workspace
  rules." That repo is an unrelated SaaS-Constitution template I had
  cloned locally for reference; its rules are not relevant to this
  task and aren't mine to redistribute. Their *existence* is mentioned
  in the conversation (the user explicitly asked me to use the
  template "for reference"), but their content is not reproduced.
- Tool **results** — file contents I read, terminal stdout, web
  search results. The PR diff is the ground truth for what got
  written, and including raw stdout would have inflated the file
  10×. Each tool call is annotated with `→ (result captured)` so
  the omission is visible.

## How it was generated

`scripts/export_cursor_transcript.py` — a stdlib-only Python script,
checked in alongside this folder. To regenerate:

```bash
python scripts/export_cursor_transcript.py \
  <path-to-cursor-jsonl> \
  docs/ai-conversations/01-cursor-session.md
```

The source JSONL lives under
`%USERPROFILE%\.cursor\projects\<workspace>\agent-transcripts\<uuid>\`
on Windows; equivalent path on macOS/Linux is
`~/.cursor/projects/<workspace>/agent-transcripts/<uuid>/`.

## Other AI tools used

None for this task. The work was done end-to-end in a single Cursor
session using Claude Opus 4.7 as the agent model. No ChatGPT, no
Claude.ai, no Cursor Tab. If a follow-up uses additional tools, their
exports would be added here as `02-*.md`, `03-*.md`, etc.
