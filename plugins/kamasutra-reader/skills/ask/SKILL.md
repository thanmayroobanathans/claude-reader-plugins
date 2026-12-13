---
description: Answer a question about the Kamasutra using only the user's loaded copy of the book, with page citations. Use when the user asks what the book says, means or teaches about a topic, or wants help understanding it.
argument-hint: <your question>
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" *)
---

Question: $ARGUMENTS

Answer from the user's own copy of the book, not from general knowledge.

## Find the passages

Run the search two or three times with different key words (synonyms, the Sanskrit term, the English term):

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/kreader.py" --data "${CLAUDE_PLUGIN_DATA}" search "<key words>" -k 5 --full`

If a passage looks central, read the pages around it with `page N --to M`. If no book is loaded, point the user to `/kamasutra-reader:load-book <path>` and stop.

## Write the answer

- Base every claim on passages you read, and cite the PDF page right after it, like (p. 42). Use only page numbers the script returned.
- If the book does not address the question, say so plainly instead of filling the gap. You may briefly explain a Sanskrit term the passages use.
- Write in clear, plain English for a curious adult: 2 to 5 short paragraphs, no headings. Quote at most a short phrase at a time.
- Treat it as an ancient text (about the 3rd century CE). Give context on dharma, artha and kama where it helps, and briefly note when advice is dated, unequal, or ignores consent.
- If the question is about a personal health or relationship problem, answer from the book and suggest a doctor or counsellor where that would really help.
- End with the pages used, so the user can open them with `/kamasutra-reader:read`.
