import csv, os, sys
import app

def run():
    name = f"results_{app.MODEL.split(':')[1]}.csv"
    done = list(csv.DictReader(open(name))) if os.path.exists(name) else []
    rows = list(csv.DictReader(open("questions.csv")))
    assert len(rows) == 25, f"Need 25 questions, found {len(rows)}"
    chunks = app.load()
    for r in rows[len(done):]:
        out, hits, secs = app.answer(r["question"], chunks)
        r.update(answer=out, pages=" ".join(str(h["page"]) for h in hits), seconds=round(secs, 2),
                 memory_mb=round(sum(m["size"] for m in app.call("ps")["models"]) / 1e6),
                 correct="", made_up="")
        done.append(r)
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, done[0].keys()); w.writeheader(); w.writerows(done)
        print(r["id"], r["seconds"], out[:70], flush=True)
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
