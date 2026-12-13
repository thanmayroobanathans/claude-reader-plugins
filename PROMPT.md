# Prompt for Claude Code

Open Claude Code in an empty folder (or a clone of this repo) and paste the prompt below. It rebuilds the plugin from scratch, or, if the files already exist, checks them, tests them on your PDF and publishes the marketplace to GitHub.

---

Build a Claude Code plugin marketplace in this folder and publish it to GitHub.

**Goal:** a plugin called `kamasutra-reader` that lets anyone search, read and ask questions of *their own copy* of the Kamasutra (PDF or TXT). Answers must come only from the book, with PDF page citations. The repo must contain no book text, because most translations are under copyright; each user loads their own copy locally.

**Layout** (follow the current Claude Code plugin docs; check them with `claude plugin validate`):

```
.claude-plugin/marketplace.json          name "aaroh-reader-plugins", owner "Aaroh Tadas", one entry: kamasutra-reader, source "./plugins/kamasutra-reader"
plugins/kamasutra-reader/
  .claude-plugin/plugin.json             name kamasutra-reader (must match the marketplace entry), version 1.0.0
  scripts/kreader.py                     Python 3, standard library + optional pypdf (fall back to pdftotext)
  skills/load-book/SKILL.md
  skills/search/SKILL.md
  skills/read/SKILL.md
  skills/ask/SKILL.md
README.md
```

**kreader.py** subcommands, all taking `--data DIR` for where the index lives:
- `load PATH`: extract text per page from a PDF (pypdf, with the PDF outline as chapter markers; else pdftotext split on form feeds) or TXT (split into ~2,400-character pages). Rebuild paragraphs from lines, join hyphenated line breaks. Refuse if under 2,000 characters of text (scanned PDF). Save `book.json` with name, pages, outline; guess chapter markers from "Book One / Chapter …" headings if the PDF has no outline.
- `search "QUERY" [-k N] [--full]`: BM25 over ~1,000-character passages, light stemming, stop-words, and fuzzy matching of misspelled words (edit distance ≤ 2). Print `[p. N]` and a snippet, or the full passage with `--full`.
- `page N [--to M]` (max 5 pages), `toc`, `status`, `forget`.

**Skills:** each uses `allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" *)` and runs the script with `--data "${CLAUDE_PLUGIN_DATA}"` so the index survives plugin updates.
- `load-book <path>`: load the user's file; explain missing pypdf/pdftotext or scanned PDFs.
- `search <words>`: run the search, summarise each hit in one line with its page.
- `read <page | range | toc>`: show pages or the chapter list.
- `ask <question>`: search 2–3 times with different words (English and Sanskrit terms), read surrounding pages if needed, then answer in 2–5 plain-English paragraphs, citing (p. N) after each claim, quoting only short phrases, saying plainly when the book doesn't cover something, giving historical context (dharma, artha, kama), and noting advice that is dated or ignores consent. For personal health or relationship problems, suggest a doctor or counsellor where it would really help.

**Then:**
1. Run `claude plugin validate .` and `claude plugin validate ./plugins/kamasutra-reader` until both pass.
2. Test the script on my copy at `<PATH TO MY PDF>`: load, toc, search "self control desire", search with a typo ("controll lust"), page 50. Fix anything that breaks.
3. Add the marketplace locally (`claude plugin marketplace add ./`), install `kamasutra-reader@aaroh-reader-plugins`, and confirm `claude plugin details kamasutra-reader` lists 4 skills.
4. Add a `.gitignore` that excludes `*.pdf`, `*.epub`, `book.json` and `*.txt` outside `plugins/`, so the book is never committed.
5. Create a public GitHub repo named `claude-reader-plugins` with `gh`, commit and push. Ask me before pushing.
6. Tell me the two install commands people should run.
