"""Scores private universities. Data: NIRF 2026 scores as republished by
distanceeducationschool.com/blog/nirf-ranking-list-top-universities/ (verify on nirfindia.org).
Columns: university score, engineering score (0 = not in engineering top 100), in pharmacy top 100."""
import csv
D = """Manipal Academy of Higher Education|69.25|52.55|0
BITS Pilani|67.24|67.02|1
Amrita Vishwa Vidyapeetham|67.05|62.46|1
SRM Institute of Science and Technology|65.26|65.83|1
Saveetha (SIMATS)|65.04|56.55|0
Vellore Institute of Technology|64.64|65.25|0
Siksha O Anusandhan|63.14|62.58|0
KIIT|62.87|58.79|0
Chandigarh University|61.27|60.46|1
JSS Academy of Higher Education|60.00|0|1
Amity University, Noida|59.68|58.53|1
Symbiosis International|59.16|56.22|0
Thapar Institute|58.87|60.97|0
KL University|58.87|58.95|0
Kalasalingam Academy|58.37|59.03|1
SASTRA|58.06|58.02|0
Lovely Professional University|57.77|55.99|1
Dr. D.Y. Patil Vidyapeeth, Pune|54.90|0|1
UPES|54.42|56.99|0
Jamia Hamdard|54.10|0|1
Graphic Era University|53.92|55.26|0
NMIMS|52.54|0|1
Sathyabama Institute|52.52|50.64|0
Shiv Nadar University|52.18|0|0
Manipal University Jaipur|51.57|52.69|0
Bharati Vidyapeeth|51.37|0|0
Jain University|50.95|48.01|0
Christ University|50.92|49.03|0
Shoolini University|50.16|0|1
Vignan's Foundation|50.06|48.27|0
Chitkara University|49.32|47.34|1"""
rows = [(n, float(u), float(e), int(p)) for n, u, e, p in (l.split("|") for l in D.split("\n"))]
mu, me = max(r[1] for r in rows), max(r[2] for r in rows)
out = sorted(([n, u, e, p, round(40*u/mu + 45*e/me + 15*p, 1)] for n, u, e, p in rows), key=lambda r: -r[4])[:25]
with open("university_scores.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "university", "nirf_university", "nirf_engineering", "in_pharmacy_top100", "fit_score"])
    w.writerows([i] + r for i, r in enumerate(out, 1))
for i, r in enumerate(out, 1): print(i, r[0], r[4])
