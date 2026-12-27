"""python evaluate.py run  -> answers; mark them by hand; python evaluate.py report FILE"""
import csv, sys
import app

def run():
    chunks = app.load()
    rows = [r for r in csv.DictReader(open("questions.csv")) if r["question"].strip()]
    assert len(rows) == 25, f"Need 25 questions, found {len(rows)}"
    app.call("generate", {"model": app.MODEL, "prompt": "hi", "stream": False})  # warm up
    for r in rows:
        out, hits, secs = app.answer(r["question"], chunks)
        r.update(answer=out, pages=" ".join(str(h["page"]) for h in hits), seconds=round(secs, 2),
                 memory_mb=round(sum(m["size"] for m in app.call("ps")["models"]) / 1e6),
                 correct="", made_up="")
        print(r["id"], r["seconds"], out[:70])
    name = f"results_{app.MODE}.csv"
    with open(name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("Saved", name)

def report(name):
    rows = list(csv.DictReader(open(name)))
    assert all(r["correct"] in ("0", "1") and r["made_up"] in ("0", "1") for r in rows), "Mark every row 0 or 1"
    n = len(rows)
    print(f"Accuracy {sum(int(r['correct']) for r in rows)}/{n}")
    print(f"Made up {sum(int(r['made_up']) for r in rows)}/{n}")
    print(f"Avg seconds {sum(float(r['seconds']) for r in rows)/n:.2f}")
    print(f"Peak model memory {max(int(r['memory_mb']) for r in rows)} MB")

run() if sys.argv[1] == "run" else report(sys.argv[2])
