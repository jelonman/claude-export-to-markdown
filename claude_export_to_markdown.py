#!/usr/bin/env python3
"""
claude_export_to_markdown.py — turn your Claude (Claude.ai) data export into clean Markdown.

Anthropic lets you export your full Claude history (Settings -> Privacy -> Export data),
which emails a ZIP containing `conversations.json`. That's a machine format. This script
converts it into one readable .md file per conversation, messages in order.

Usage:
    python3 claude_export_to_markdown.py conversations.json -o out/
    python3 claude_export_to_markdown.py claude-export.zip -o out/

No dependencies — Python 3 standard library only. Everything runs locally.
"""
import argparse
import json
import os
import re
import zipfile
from datetime import datetime, timezone

ROLE_LABELS = {"human": "You", "assistant": "Claude", "user": "You"}


def _load_export(path):
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.endswith("conversations.json")), None)
            if not name:
                raise SystemExit("No conversations.json found inside the zip.")
            with z.open(name) as f:
                return json.loads(f.read().decode("utf-8"))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _slug(text, fallback):
    s = re.sub(r"[^\w\- ]+", "", (text or "").strip()).strip().replace(" ", "-").lower()
    return (s or fallback)[:80]


def _fmt_time(t):
    if t is None or t == "":
        return ""
    # Claude uses ISO strings; tolerate unix seconds too.
    if isinstance(t, (int, float)):
        try:
            return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        except (ValueError, OSError, OverflowError):
            return ""
    try:
        return datetime.fromisoformat(str(t).replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ""


def _msg_text(msg):
    # Prefer the flat `text`; fall back to joining content blocks.
    if msg.get("text"):
        return msg["text"].strip()
    blocks = msg.get("content")
    if isinstance(blocks, list):
        parts = []
        for b in blocks:
            if isinstance(b, dict):
                parts.append(b.get("text") or b.get("input", "") or "")
            elif isinstance(b, str):
                parts.append(b)
        return "\n".join(p for p in parts if p).strip()
    if isinstance(blocks, str):
        return blocks.strip()
    return ""


def convo_to_markdown(convo):
    title = convo.get("name") or convo.get("title") or "Untitled conversation"
    created = _fmt_time(convo.get("created_at") or convo.get("create_time"))
    lines = [f"# {title}", ""]
    if created:
        lines += [f"*Exported Claude conversation — started {created} UTC*", ""]
    msgs = convo.get("chat_messages") or convo.get("messages") or []
    for m in msgs:
        sender = (m.get("sender") or m.get("role") or ((m.get("author") or {}).get("role")) or "human").lower()
        text = _msg_text(m)
        if not text:
            continue
        lines += [f"**{ROLE_LABELS.get(sender, sender.title())}:**", "", text, ""]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Convert a Claude conversations.json export to Markdown.")
    ap.add_argument("input", help="Path to conversations.json OR the Claude export .zip")
    ap.add_argument("-o", "--out", default="claude-markdown", help="Output directory (default: claude-markdown)")
    args = ap.parse_args()

    data = _load_export(args.input)
    convos = data if isinstance(data, list) else data.get("conversations", [data])

    os.makedirs(args.out, exist_ok=True)
    used, n = set(), 0
    for i, convo in enumerate(convos):
        if not isinstance(convo, dict):
            continue
        base = _slug(convo.get("name") or convo.get("title"), f"conversation-{i+1}")
        name, k = base, 2
        while name in used:
            name, k = f"{base}-{k}", k + 1
        used.add(name)
        with open(os.path.join(args.out, f"{name}.md"), "w", encoding="utf-8") as f:
            f.write(convo_to_markdown(convo))
        n += 1
    print(f"Wrote {n} conversation(s) to {args.out}/")


if __name__ == "__main__":
    main()
