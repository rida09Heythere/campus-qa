"""Offline cited Q&A over one PDF. Needs Ollama running locally."""
import json, math, os, re, time, urllib.request
from collections import Counter
from pypdf import PdfReader

OLLAMA = "http://localhost:11434/api/"
MODEL = os.getenv("MODEL", "qwen2.5:1.5b")
MODE = os.getenv("MODE", "keyword")          # keyword | hybrid
NO = "NOT IN DOCUMENT"

def call(path, body=None):
    data = json.dumps(body).encode() if body else None
    with urllib.request.urlopen(urllib.request.Request(OLLAMA + path, data), timeout=1800) as r:
        return json.load(r)

def embed(texts):
    return call("embed", {"model": "all-minilm", "input": texts, "truncate": True})["embeddings"]

def words(t):
    return re.findall(r"[a-z0-9]+", t.lower())

def load(pdf="document.pdf", size=80, overlap=15):
    chunks = []
    for n, page in enumerate(PdfReader(pdf).pages, 1):
        w = (page.extract_text() or "").split()
        for i in range(0, len(w), size - overlap):
            chunks.append({"page": n, "text": " ".join(w[i:i + size])})
    for c in chunks:
        c["tf"] = Counter(words(c["text"]))
    if MODE == "hybrid":
        for i in range(0, len(chunks), 32):
            part = chunks[i:i + 32]
            for c, v in zip(part, embed([c["text"] for c in part])):
                c["vec"] = v
    return chunks

def search(q, chunks, k=2):
    N = len(chunks)
    avg = sum(sum(c["tf"].values()) for c in chunks) / N
    df = Counter(t for c in chunks for t in c["tf"])
    def bm25(c):
        L = sum(c["tf"].values())
        return sum(math.log(1 + (N - df[t] + .5) / (df[t] + .5)) * c["tf"][t] * 2.5 /
                   (c["tf"][t] + 1.5 * (.25 + .75 * L / avg)) for t in set(words(q)) if t in c["tf"])
    ranks = [sorted(range(N), key=lambda i: -bm25(chunks[i]))]
    if MODE == "hybrid":
        v = embed([q])[0]
        ranks.append(sorted(range(N), key=lambda i: -sum(a * b for a, b in zip(v, chunks[i]["vec"]))))
    score = Counter()
    for r in ranks:                           # reciprocal rank fusion
        for pos, i in enumerate(r):
            score[i] += 1 / (60 + pos)
    return [chunks[i] for i, _ in score.most_common(k)]

def answer(q, chunks):
    start = time.time()
    hits = search(q, chunks)
    ctx = "\n\n".join(f"[page {c['page']}] {c['text']}" for c in hits)
    prompt = (f"Answer using ONLY the passages. Cite pages like [page 3]. Answer in at most two short sentences. "
              f"If the passages do not contain the answer, reply exactly: {NO}\n\n{ctx}\n\nQuestion: {q}\nAnswer:")
    out = call("generate", {"model": MODEL, "prompt": prompt, "stream": False,
                            "options": {"temperature": 0, "num_ctx": 2048, "num_predict": 180}})["response"].strip()
    return out, hits, time.time() - start

def ui():
    import streamlit as st
    st.title("Campus Q&A (runs on this laptop)")
    st.caption(f"Model: {MODEL} · Search: {MODE} · No cloud calls")
    docs = st.cache_resource(load)()
    q = st.text_input("Ask about the document")
    if q:
        with st.spinner("Thinking locally..."):
            out, hits, secs = answer(q, docs)
        st.write(out)
        st.caption(f"{secs:.1f} s. Passages the model was given:")
        for c in hits:
            with st.expander(f"PDF page {c['page']}"):
                st.write(c["text"])

if __name__ == "__main__":
    ui()
