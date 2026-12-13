---
description: Show pages or the chapter list of the user's loaded copy of the Kamasutra. Use when the user asks to read a page, a range of pages, or see the table of contents.
argument-hint: <page number, a range like 40-42, or "toc">
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" *)
---

The user wants to read: $ARGUMENTS

- For `toc` (or no argument): run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" --data "${CLAUDE_PLUGIN_DATA}" toc` and show the chapter list.
- For a page N: run the script with `page N`. For a range N-M: `page N --to M` (at most 5 pages at a time).
- Show the page text to the user as returned; this is their own copy of the book. Page numbers are PDF page numbers, which can differ from the printed numbers.
- If no book is loaded, point the user to `/kamasutra-reader:load-book <path>`.
