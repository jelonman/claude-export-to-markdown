# claude-export-to-markdown

Turn your **Claude (Claude.ai) data export** into clean, readable Markdown — one file per conversation.

Anthropic lets you download your full Claude history (**Settings → Privacy → Export data**), which
emails a ZIP containing `conversations.json`. That file is a machine format you can't read. This tiny
script converts it into tidy `.md` files you can browse, grep, commit, or drop into your notes app.

```bash
python3 claude_export_to_markdown.py conversations.json -o out/
# or point it straight at the downloaded zip:
python3 claude_export_to_markdown.py claude-export.zip -o out/
```

- ✅ Accepts the raw export **.zip** or the extracted `conversations.json`
- ✅ No dependencies — Python 3 standard library only; runs entirely locally
- ✅ Handles Claude's `chat_messages` format (flat `text` and `content` blocks)

Example output:

```markdown
# Designing a rate limiter

*Exported Claude conversation — started 2024-05-29 16:26 UTC*

**You:**

How should I design a token-bucket rate limiter?

**Claude:**

Use a token bucket: refill N tokens/sec, each request consumes one.
```

## Want your Claude history searchable?

Markdown is great for reading and grepping. If you want your Claude history (alongside ChatGPT and
Gemini) **searchable by keyword and meaning**, with the ability to ask questions answered from your own
past chats with citations, that's **[Backscroll](https://backscroll.xyz)** — upload the same export and
go. To grab a single Claude conversation in one click instead of the full export, there's
**[AI Chat Exporter](https://petescribe5.gumroad.com/l/tbnxg)**.

## Also useful (ChatGPT export tools)
- [chatgpt-export-to-markdown](https://github.com/jelonman/chatgpt-export-to-markdown) — same, for ChatGPT
- [chatgpt-export-stats](https://github.com/jelonman/chatgpt-export-stats) — wrapped-style ChatGPT stats
- [chatgpt-export-search](https://github.com/jelonman/chatgpt-export-search) — search your ChatGPT export from the CLI

## License

MIT — do whatever you like.
