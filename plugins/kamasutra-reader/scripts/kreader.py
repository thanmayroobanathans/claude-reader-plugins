#!/usr/bin/env python3
"""kreader: load, search and read your own copy of the Kamasutra (or any book).

The plugin ships no book text. `load` extracts text from a PDF or TXT you own
into a local index; `search`, `page`, `toc` and `status` read that index.

Usage:
  kreader.py [--data DIR] load PATH
  kreader.py [--data DIR] search "QUERY" [-k 5] [--full]
  kreader.py [--data DIR] page N [--to M]
  kreader.py [--data DIR] toc
  kreader.py [--data DIR] status
  kreader.py [--data DIR] forget
"""
import argparse, json, math, os, re, shutil, subprocess, sys, unicodedata
from collections import Counter

STOP = set("""the and that this with from have for are was were been being has had not but his her him she they
them their there which what when where who whom will would should could into onto upon than then also such these
those other some any all one its our your you yours about over very more most only own same both each few just can
may might must shall does did doing done how why out off per via let lets thus hence whether while said says say
book chapter page""".split())


def stem(w):
    if len(w) > 5 and w.endswith("ing"): w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"): w = w[:-2]
    elif len(w) > 4 and w.endswith("ies"): w = w[:-3] + "y"
    elif len(w) > 4 and w.endswith("es"): w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"): w = w[:-1]
    # controlled/controll -> control, so a doubled-letter typo hits the real word
    if len(w) > 4 and w[-1] == w[-2] and w[-1] != "s": w = w[:-1]
    return w


def words(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z]+", s)


def toks(s):
    return [stem(w) for w in words(s) if len(w) > 2 and w not in STOP]


def paragraphs(lines):
    lines = [l.strip() for l in lines]
    mx = max([40] + [len(l) for l in lines])
    out, cur = [], ""
    for t in lines:
        if not t: continue
        cur = (cur[:-1] + t if cur.endswith("-") else cur + " " + t) if cur else t
        if re.search(r"[.?!:'\"’”]$", t) and len(t) < mx * 0.8:
            out.append(cur); cur = ""
    if cur: out.append(cur)
    return "\n\n".join(out)


# ---------- loading ----------
def read_pdf(path):
    outline = []
    try:
        import pypdf
        r = pypdf.PdfReader(path)
        pages = [paragraphs(re.sub(r"\u00ad\s*", "", p.extract_text() or "").split("\n")) for p in r.pages]

        def walk(items, depth):
            for it in items:
                if isinstance(it, list):
                    if depth < 1: walk(it, depth + 1)
                    continue
                try:
                    outline.append({"title": ("  " * depth) + it.title.strip(),
                                    "page": r.get_destination_page_number(it) + 1})
                except Exception:
                    pass
        try: walk(r.outline, 0)
        except Exception: pass
    except ImportError:
        if not shutil.which("pdftotext"):
            sys.exit("Need either the pypdf package (pip install pypdf) or the pdftotext tool (poppler).")
        raw = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=True).stdout
        pages = [paragraphs(p.split("\n")) for p in raw.split("\f")]
        if pages and not pages[-1].strip(): pages.pop()
    return pages, outline


def read_txt(path):
    t = open(path, encoding="utf-8", errors="replace").read().replace("\r", "")
    paras = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", t)]
    pages, buf, n = [], [], 0
    for p in filter(None, paras):
        buf.append(p); n += len(p)
        if n > 2400: pages.append("\n\n".join(buf)); buf, n = [], 0
    if buf: pages.append("\n\n".join(buf))
    return pages, []


def guess_outline(pages):
    out = []
    pat = re.compile(r"^(book|part)\s+(one|two|three|four|five|six|seven|[ivx]+|\d+)\b|^chapter\s+\w+", re.I)
    # pdftotext splits heading letters ("B OOK ONE ... CHA PTER O N E") and glues them to the text
    caps = re.compile(r"(BOOK|PART)(ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|[IVX]+|\d+)|CHAPTER")
    for i, p in enumerate(pages):
        for para in p.split("\n\n"):
            if len(para) < 70 and pat.search(para):
                out.append({"title": para, "page": i + 1})
            elif caps.match(re.sub(r"\s+", "", para[:40])):
                title = re.split(r"\[|\bC\s*H\s*A\s*P\s*T\s*E\s*R\s*(?=[A-Z ]{3})", para)[0] or para
                out.append({"title": " ".join(title.split())[:60] or para[:60], "page": i + 1})
    return out


# ---------- index ----------
class Index:
    def __init__(self, book):
        self.book = book
        self.chunks = []
        for i, txt in enumerate(book["pages"]):
            buf = ""
            for p in txt.split("\n\n"):
                if buf and len(buf) + len(p) > 1000:
                    self.chunks.append({"page": i + 1, "text": buf}); buf = ""
                buf = buf + "\n\n" + p if buf else p
            if buf.strip(): self.chunks.append({"page": i + 1, "text": buf})
        self.df = Counter()
        total = 0
        for c in self.chunks:
            t = toks(c["text"]); c["len"] = len(t); total += len(t)
            c["tf"] = Counter(t); self.df.update(c["tf"].keys())
        self.N = len(self.chunks); self.avg = total / max(1, self.N)

    def fix(self, terms):
        fixes, out = [], []
        for t in terms:
            if t in self.df or len(t) < 5: out.append(t); continue
            best, bd = None, 3
            for w in self.df:
                if abs(len(w) - len(t)) > 2: continue
                d = lev(t, w)
                if d < bd or (d == bd and best and self.df[w] > self.df[best]): best, bd = w, d
            if best and bd <= 2: fixes.append(best); out.append(best)
            else: out.append(t)
        return out, fixes

    def search(self, q, k=5):
        terms, fixes = self.fix(list(dict.fromkeys(toks(q))))
        k1, b = 1.4, 0.75
        res = []
        for c in self.chunks:
            s = 0.0
            for t in terms:
                f = c["tf"].get(t)
                if not f: continue
                n = self.df[t]
                s += math.log(1 + (self.N - n + 0.5) / (n + 0.5)) * f * (k1 + 1) / (f + k1 * (1 - b + b * c["len"] / self.avg))
            if s > 0: res.append((s, c))
        res.sort(key=lambda x: -x[0])
        return [c for _, c in res[:k]], len(res), terms, fixes


def lev(a, b):
    p = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        c = [i]
        for j in range(1, len(b) + 1):
            c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] != b[j - 1])))
        p = c
    return p[-1]


def snippet(text, terms):
    ws = text.split()
    first = next((i for i, w in enumerate(ws) if (words(w) or [""])[0] and stem(words(w)[0]) in terms), 0)
    s = max(0, first - 30)
    return ("… " if s else "") + " ".join(ws[s:s + 70]) + " …"


# ---------- commands ----------
def book_path(data): return os.path.join(data, "book.json")


def load_book(data):
    try:
        return json.load(open(book_path(data), encoding="utf-8"))
    except FileNotFoundError:
        sys.exit("No book loaded yet. Run the load-book skill with the path to your PDF or TXT copy.")


def main():
    ap = argparse.ArgumentParser(description="Search and read your own copy of a book.")
    ap.add_argument("--data", default=os.environ.get("KREADER_DATA") or os.path.expanduser("~/.kamasutra-reader"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("load"); s.add_argument("path")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("-k", type=int, default=5); s.add_argument("--full", action="store_true")
    s = sub.add_parser("page"); s.add_argument("n", type=int); s.add_argument("--to", type=int)
    sub.add_parser("toc"); sub.add_parser("status"); sub.add_parser("forget")
    a = ap.parse_args()
    os.makedirs(a.data, exist_ok=True)

    if a.cmd == "load":
        path = os.path.expanduser(a.path)
        if not os.path.isfile(path): sys.exit(f"File not found: {path}")
        pages, outline = read_pdf(path) if path.lower().endswith(".pdf") else read_txt(path)
        if sum(len(p) for p in pages) < 2000:
            sys.exit("No readable text found. The PDF may be scanned images only; use a PDF with selectable text or a TXT file.")
        book = {"name": os.path.splitext(os.path.basename(path))[0], "pages": pages, "outline": outline or guess_outline(pages)}
        json.dump(book, open(book_path(a.data), "w", encoding="utf-8"), ensure_ascii=False)
        print(f"Loaded '{book['name']}': {len(pages)} pages, {len(book['outline'])} chapter markers. Index stored in {a.data}")
    elif a.cmd == "status":
        try:
            b = json.load(open(book_path(a.data), encoding="utf-8"))
            print(f"Loaded: '{b['name']}', {len(b['pages'])} pages, {len(b['outline'])} chapter markers.")
        except FileNotFoundError:
            print("No book loaded.")
    elif a.cmd == "forget":
        try: os.remove(book_path(a.data)); print("Removed the stored book text.")
        except FileNotFoundError: print("No book was stored.")
    elif a.cmd == "toc":
        b = load_book(a.data)
        if not b["outline"]: print("No chapter markers found; use `page N` to read.")
        for o in b["outline"]: print(f"p. {o['page']:>4}  {o['title']}")
    elif a.cmd == "page":
        b = load_book(a.data); last = len(b["pages"])
        lo = max(1, a.n); hi = min(last, a.to or a.n, lo + 4)
        if lo > last: sys.exit(f"Page {a.n} is past the end; the book has {last} pages.")
        for n in range(lo, hi + 1):
            print(f"===== PDF page {n} of {last} =====\n{b['pages'][n - 1] or '(no text on this page)'}\n")
    elif a.cmd == "search":
        idx = Index(load_book(a.data))
        hits, total, terms, fixes = idx.search(a.query, a.k)
        if fixes: print(f"(also matched similar spellings: {', '.join(fixes)})")
        print(f"{total} matching passages; top {len(hits)}:\n")
        for h in hits:
            print(f"[p. {h['page']}]\n{h['text'] if a.full else snippet(h['text'], set(terms))}\n")


if __name__ == "__main__":
    main()
