# aaroh-reader-plugins

A [Claude Code](https://code.claude.com) plugin marketplace for reading and study tools.

| Plugin | Version | Description |
|---|---|---|
| `kamasutra-reader` | 1.0.0 | Search, read and ask questions of **your own copy** of the Kamasutra. Answers come only from the book and cite page numbers. |

## Installation

```bash
claude plugin marketplace add thanmayroobanathans/claude-reader-plugins
claude plugin install kamasutra-reader@aaroh-reader-plugins
```

Or, inside a Claude Code session: `/plugin marketplace add thanmayroobanathans/claude-reader-plugins`, then `/plugin` to browse and install.

### Requirements

- Python 3
- For PDFs, either `pypdf` (`pip install pypdf`) or `pdftotext` (poppler). Plain-text files need nothing extra.

## Usage

```text
/kamasutra-reader:load-book ~/Books/kamasutra.pdf
/kamasutra-reader:ask What does the book say about self-control?
/kamasutra-reader:search marriage duties
/kamasutra-reader:read 42
/kamasutra-reader:read toc
```

| Skill | Purpose |
|---|---|
| `load-book` | Load a PDF or TXT you own; `forget` removes it |
| `ask` | Answer a question from the book only, with page citations |
| `search` | Ranked keyword search with PDF page numbers |
| `read` | Show a page, a range such as `40-42`, or the table of contents |

Claude also uses these skills automatically when you ask about the book in plain language. All of them run `scripts/kreader.py`, which uses the Python standard library plus an optional PDF extractor and makes no network calls.

## Web version

A browser version needs no installation. Visitors open their own PDF or TXT, which is read in the browser and never uploaded, then use Ask, Search and Read. The site contains no book text.

- **GitHub Pages** (no account needed): https://thanmayroobanathans.github.io/claude-reader-plugins/. Ask runs the open-source Qwen3 model in the browser through [WebLLM](https://github.com/mlc-ai/web-llm) (both Apache-2.0). It needs a WebGPU browser (recent Chrome or Edge on desktop, or Chrome on recent Android) and a one-time model download of about 1–2.3 GB.
- **claude.ai** (Ask uses Claude; for signed-in Claude users): https://claude.ai/artifact/AvnnPEU9mqttCEEJDEQqzs

Source: `docs/index.html`.

## Copyright and book text

This repository contains **no book text**. Each user loads a copy they own, and the extracted text stays in the plugin's data folder on their own machine. Do not commit a copyrighted PDF to this repository. The 1883 Burton translation is in the public domain and freely available from Project Gutenberg.

## Development

```bash
claude plugin validate .
claude plugin marketplace add ./      # test from a local clone
claude plugin install kamasutra-reader@aaroh-reader-plugins
```

Bump `version` in `plugins/kamasutra-reader/.claude-plugin/plugin.json` whenever you publish changes, so users receive the update. `PROMPT.md` contains the full specification used to build the plugin.

## Repository structure

```text
.claude-plugin/marketplace.json        marketplace manifest
plugins/kamasutra-reader/
  .claude-plugin/plugin.json           plugin manifest
  scripts/kreader.py                   load, search and read engine
  skills/{load-book,ask,search,read}/  the four skills
docs/index.html                        browser version (GitHub Pages)
PROMPT.md                              build specification
```
