"""Course-aware search: if a question names a course or code, search only that course.
Run: MODE=hybrid MODEL=qwen2.5:0.5b python better.py   (saves results_better.csv)"""
import csv, os, re
from collections import Counter
from pypdf import PdfReader
import app

HEADINGS = {"objective": r"course objective", "practical": r"practicals\s*:|list of practicals|laboratory",
            "experiment": r"laboratory|experiments", "content": r"course content",
            "methodology": r"course methodology", "textbook": r"text ?books|references"}
original_search = app.search

def norm(t):
    t = t.lower().replace("dsa", "data structure and algorithms").replace("structures", "structure")
    return " " + " ".join(w for w in re.findall(r"[a-z0-9]+", t) if w != "and") + " "

def short(title):
    """'Chemistry-I' and 'Universal Human Values-II: ...' match without the part number."""
    return re.sub(r" (i|ii|iii) .*$", " ", title)

def load(pdf="document.pdf", size=80, overlap=15):
    sections = [{"code": "", "title": "", "parts": []}]
    for n, page in enumerate(PdfReader(pdf).pages, 1):
        for piece in re.split(r"(?=Course [Cc]ode\s*(?::|UHV))|(?=\*{5,})", page.extract_text() or ""):
            code = re.match(r"Course [Cc]ode\s*:?\s*([^\n]*)", piece)
            if code:
                title = re.search(r"Course Title\s*:?\s*([\s\S]*?)\n\s*(?:Number of|Scheme|$)", piece)
                sections.append({"code": code[1].replace(" ", "").upper(),
                                 "title": norm(title[1]) if title else "", "parts": []})
            if piece.startswith("*"):
                sections.append({"code": "", "title": "", "parts": []})
            sections[-1]["parts"].append((n, piece))
    chunks = []
    for s in sections:
        for page, text in s["parts"]:
            w = text.split()
            for i in range(0, len(w), size - overlap):
                t = " ".join(w[i:i + size])
                label = f"Course {s['code']}{s['title']}: " if s["code"] else ""
                chunks.append({"page": page, "text": label + t, "code": s["code"], "title": s["title"],
                               "tf": Counter(app.words(label + t))})
    if app.MODE == "hybrid":
        for i in range(0, len(chunks), 32):
            part = chunks[i:i + 32]
            for c, v in zip(part, app.embed([c["text"] for c in part])):
                c["vec"] = v
    return chunks

def search(q, chunks, *args):
    nq = norm(q)
    codes = set(re.findall(r"\b[A-Z]{2}\d{3}\b", q.upper()))
    pool = [c for c in chunks if c["code"] in codes]
    if not pool:
        found = [c["title"] for c in chunks
                 if len(short(c["title"]).strip()) > 6 and short(c["title"]) in nq]
        if found:
            best = max(found, key=len)
            pool = [c for c in chunks if c["title"] == best]
    if not pool:
        return original_search(q, chunks, *args)
    hits = original_search(q, pool, *args)
    for word, heading in HEADINGS.items():
        if word in q.lower():
            start = next((i for i, c in enumerate(pool) if re.search(heading, c["text"], re.I)), None)
            if start is not None:
                return pool[start:start + len(hits)]
    return hits

app.search = search

def run():
    chunks = load()
    rows = list(csv.DictReader(open("questions.csv")))
    done = list(csv.DictReader(open("results_better.csv"))) if os.path.exists("results_better.csv") else []
    for r in rows[len(done):]:
        out, hits, secs = app.answer(r["question"], chunks)
        r.update(answer=out, pages=" ".join(str(h["page"]) for h in hits), seconds=round(secs, 2),
                 memory_mb=round(sum(m["size"] for m in app.call("ps")["models"]) / 1e6), correct="", made_up="")
        done.append(r)
        with open("results_better.csv", "w", newline="") as f:
            w = csv.DictWriter(f, done[0].keys()); w.writeheader(); w.writerows(done)
        print(r["id"], r["seconds"], out, flush=True)
    print("Saved results_better.csv")

if __name__ == "__main__":
    run()
