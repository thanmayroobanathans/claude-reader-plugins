# aaroh-reader-plugins

A Claude Code plugin marketplace. It currently lists one plugin:

| Plugin | What it does |
| --- | --- |
| `kamasutra-reader` | Search, read and ask questions of **your own copy** of the Kamasutra. Answers come only from the book and cite page numbers. |

## Install

```bash
claude plugin marketplace add thanmayroobanathans/claude-reader-plugins
claude plugin install kamasutra-reader@aaroh-reader-plugins
```

Or inside a Claude Code session: `/plugin marketplace add thanmayroobanathans/claude-reader-plugins`, then `/plugin` to browse and install.

## Website

A browser version for anyone, no install: visitors open their own PDF or TXT (read in the browser, never uploaded), then Ask, Search and Read. The site holds no book text.

- On claude.ai (Ask uses Claude, for signed-in Claude users): https://claude.ai/artifact/AvnnPEU9mqttCEEJDEQqzs
- On GitHub Pages (no account needed): https://thanmayroobanathans.github.io/claude-reader-plugins/ . Ask runs the open-source Qwen3 model inside the browser with [WebLLM](https://github.com/mlc-ai/web-llm) (both Apache-2.0), on the reader's own copy. Needs a WebGPU browser (recent Chrome or Edge on a computer, Chrome on recent Android) and a one-time model download of about 1 to 2.3 GB.

Source: `docs/index.html`.

## Use

```
/kamasutra-reader:load-book ~/Books/kamasutra.pdf
/kamasutra-reader:ask What does the book say about self-control?
/kamasutra-reader:search marriage duties
/kamasutra-reader:read 42
/kamasutra-reader:read toc
```

Claude also picks these skills on its own when you ask about the book in plain words.

## Requirements

Python 3, plus either `pypdf` (`pip install pypdf`) or `pdftotext` (poppler) for PDFs. TXT files need nothing extra.

## About the book text

This repository contains **no book text**. Each user loads a copy they own; the extracted text stays in the plugin's data folder on their machine (`/kamasutra-reader:load-book` with `forget` removes it). Don't commit a copyrighted PDF to this repo. The 1883 Burton translation is public domain (Project Gutenberg) if someone needs a free copy.

## Develop

```bash
claude plugin validate .
claude plugin marketplace add ./      # test from a local clone
claude plugin install kamasutra-reader@aaroh-reader-plugins
```

Bump `version` in `plugins/kamasutra-reader/.claude-plugin/plugin.json` when you publish changes so users get the update.
