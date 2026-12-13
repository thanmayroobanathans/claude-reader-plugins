---
description: Keyword search in the user's loaded copy of the Kamasutra, returning ranked passages with PDF page numbers. Use when the user wants to find where the book mentions something.
argument-hint: <words to search for>
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" *)
---

Search the loaded book for: $ARGUMENTS

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" --data "${CLAUDE_PLUGIN_DATA}" search "<query>" -k 8`
   (pass the user's words as the query; the search ranks by relevance and tolerates small misspellings).
2. If it says no book is loaded, point the user to `/kamasutra-reader:load-book <path>`.
3. Show the results as a short list: page number, then one line on what that passage is about in your own words, with at most a short quoted phrase. Do not paste whole passages.
4. Offer to open any page with `/kamasutra-reader:read <page>` or to answer a question about the results.
