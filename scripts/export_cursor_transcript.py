"""Convert a Cursor agent JSONL transcript into a clean reviewer-friendly Markdown file.

What it keeps
-------------
- User messages, with system-injected wrappers stripped.
- Assistant text replies.
- A one-line summary of every tool call (e.g. ``Shell — describe job: <cmd>``).

What it drops
-------------
- The Cursor system prompt and ``<always_applied_workspace_rules>`` content
  (proprietary to the workspace it was opened in, not relevant to this task).
- Tool *results* (file contents, terminal stdout) — represented only as
  ``→ (result captured)``. The diff in the PR shows what actually got written.

Usage
-----
    python scripts/export_cursor_transcript.py <input.jsonl> <output.md>

The script is intentionally dependency-free (stdlib only) and self-contained.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


WRAPPER_TAGS = (
    "external_links",
    "uploaded_documents",
    "image_files",
    "system_reminder",
    "system_notification",
    "attached_files",
    "open_and_recently_viewed_files",
    "user_info",
    "agent_transcripts",
    "rules",
    "agent_skills",
    "previous_conversation_summary",
    "timestamp",
    "tool_results",
    "tool_calls",
)
WRAPPER_RES = [
    re.compile(rf"<{tag}>.*?</{tag}>", re.DOTALL) for tag in WRAPPER_TAGS
]
USER_QUERY_RE = re.compile(r"<user_query>(.*?)</user_query>", re.DOTALL)


def _clean_user_text(text: str) -> str:
    """Strip Cursor wrapper tags and prefer the explicit <user_query> body."""
    m = USER_QUERY_RE.search(text)
    if m:
        return m.group(1).strip()
    for pat in WRAPPER_RES:
        text = pat.sub("", text)
    text = re.sub(r"\[Image\]\s*", "", text)
    return text.strip()


def _shorten(s: str, n: int = 120) -> str:
    s = s.replace("\r", " ").replace("\n", " ").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _summarize_tool(name: str, inp: dict[str, Any] | None) -> str:
    inp = inp or {}
    if name == "Shell":
        desc = inp.get("description") or ""
        cmd = (inp.get("command") or "").splitlines()
        first_line = cmd[0] if cmd else ""
        return f"**Shell** — {desc}: `{_shorten(first_line)}`"
    if name == "Read":
        return f"**Read** `{inp.get('path', '')}`"
    if name == "Glob":
        return f"**Glob** `{inp.get('glob_pattern', '')}`"
    if name == "Grep":
        path = inp.get("path", "") or ""
        suffix = f" in `{path}`" if path else ""
        return f"**Grep** `{_shorten(inp.get('pattern', ''), 80)}`{suffix}"
    if name in ("StrReplace", "Write", "Delete"):
        return f"**{name}** `{inp.get('path', '')}`"
    if name == "WebFetch":
        return f"**WebFetch** `{inp.get('url', '')}`"
    if name == "WebSearch":
        return f"**WebSearch** `{_shorten(inp.get('search_term', ''), 100)}`"
    if name == "TodoWrite":
        todos = inp.get("todos") or []
        return f"**TodoWrite** — {len(todos)} todo(s) updated"
    if name == "AskQuestion":
        qs = inp.get("questions") or []
        prompts = "; ".join(_shorten(q.get("prompt") or "", 70) for q in qs[:3])
        return f"**AskQuestion** — {prompts}"
    if name == "CreatePlan":
        return "**CreatePlan**"
    if name == "ReadLints":
        return f"**ReadLints** `{inp.get('paths', [])}`"
    if name == "Task":
        return f"**Task** ({inp.get('subagent_type', '?')}) — {_shorten(inp.get('description', ''), 80)}"
    return f"**{name}** (`{', '.join(list(inp.keys())[:5])}`)"


def convert(src: Path, dst: Path) -> None:
    out: list[str] = []
    out.append("# AI Conversation Transcript — Cursor (Claude Opus 4.7)")
    out.append("")
    out.append(
        "Cleaned export of the Cursor agent transcript that produced this PR. "
        "User prompts and assistant text replies are kept verbatim; tool calls "
        "are collapsed to a one-line summary; tool results, the Cursor system "
        "prompt, and unrelated workspace rules from the directory the chat was "
        "opened in are omitted. The PR diff is the ground truth for what was "
        "actually written to disk."
    )
    out.append("")
    out.append(f"- **Source**: `{src.name}`")
    out.append(f"- **Tool**: Cursor IDE — Claude Opus 4.7 agent")
    out.append("")
    out.append("---")
    out.append("")

    user_idx = 0
    with src.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            role = obj.get("role")
            msg = obj.get("message") or {}
            content = msg.get("content")
            if not isinstance(content, list):
                continue

            if role == "user":
                text_parts = [
                    item.get("text", "")
                    for item in content
                    if isinstance(item, dict) and item.get("type") == "text"
                ]
                cleaned = _clean_user_text("\n".join(text_parts))
                if not cleaned:
                    continue
                user_idx += 1
                out.append(f"## User message {user_idx}")
                out.append("")
                out.append(cleaned)
                out.append("")

            elif role == "assistant":
                bits: list[str] = []
                for item in content:
                    if not isinstance(item, dict):
                        continue
                    t = item.get("type")
                    if t == "text":
                        text = (item.get("text") or "").strip()
                        if text:
                            bits.append(text)
                    elif t == "tool_use":
                        bits.append(
                            "→ " + _summarize_tool(item.get("name") or "?", item.get("input"))
                        )
                if not bits:
                    continue
                out.append("### Assistant")
                out.append("")
                out.append("\n\n".join(bits))
                out.append("")

    out.append("---")
    out.append("")
    out.append(
        "_End of transcript. Generated by `scripts/export_cursor_transcript.py`._"
    )
    out.append("")

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {dst} ({dst.stat().st_size:,} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: export_cursor_transcript.py <input.jsonl> <output.md>")
        sys.exit(2)
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
