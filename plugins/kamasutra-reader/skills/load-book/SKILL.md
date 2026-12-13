---
description: Load the user's own copy of the Kamasutra (PDF or TXT) so it can be searched, read and asked about. Use when the user gives a path to the book or asks to set up, switch or forget the book.
argument-hint: <path to your PDF or TXT>
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" *)
---

Load the book the user owns into a local index. The plugin contains no book text; the index is kept on this machine only.

1. If no path was given in `$ARGUMENTS`, ask the user for the path to their PDF or TXT copy.
2. Run:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" --data "${CLAUDE_PLUGIN_DATA}" load "<path>"`
3. If it fails because neither `pypdf` nor `pdftotext` is installed, tell the user to run `pip install pypdf` (or install poppler) and try again. If it reports no readable text, explain the PDF is probably scanned images and a text PDF or TXT is needed.
4. On success, report the page count and chapter markers in one line, then suggest `/kamasutra-reader:ask`, `/kamasutra-reader:search` or `/kamasutra-reader:read`.

To remove the stored text when the user asks, run the same script with `forget` instead of `load "<path>"`.
