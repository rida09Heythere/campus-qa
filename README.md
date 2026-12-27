# Campus Q&A: cited answers, fully on device

## Run (download time depends on your internet)
1. Install Ollama (https://ollama.com) and Python 3.10+, then clone this repo.
2. `ollama pull qwen2.5:0.5b && ollama pull all-minilm`
3. `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
4. `MODE=hybrid MODEL=qwen2.5:0.5b python web.py`

## Evaluate
Answers and marks: results_keyword.csv, results_hybrid.csv, results_better.csv.
To repeat the course-aware run, remove results_better.csv, then `MODE=hybrid MODEL=qwen2.5:0.5b python better.py`.

## Results (qwen2.5:0.5b, 2.7 GB ARM Chromebook, 25 questions)
| | Keyword | Hybrid | Course-aware |
|---|---|---|---|
| Correct | 9 | 9 | 15 |
| Made up | 10 | 10 | 7 |
| Not-in-PDF refused (of 5) | 1 | 2 | 2 |
| Median seconds | 127 | 26 | 26 |
| Model memory MB | 603 | 653 | 653 |

Course-aware search was built after seeing failures on these same questions, so its score may be optimistic. Speed differences between runs may include heat or other load. Answers were marked against the PDF with AI help.

Worst failures and next fixes:
1. Told a student they will not get placement. Fix: refuse when the passages do not answer.
2. Listed textbook titles as Mechanics topics. Fix: keep references apart from course content.
3. Wrong highest-credit subject in semester 8. Fix: read tables as rows.

## University fit score (`python score.py`)
40% NIRF university score (overall institutional strength), 45% NIRF engineering score
(technical base to adopt AI), 15% in pharmacy top 100 (several disciplines with their own data).
Limits: secondary copy of NIRF 2025; no data on budget or buying intent; private/deemed status
is not verified against the UGC list; MAHE's engineering score is that of its Manipal Institute of Technology.

### Why these five are on top
1. BITS Pilani (98.8): near the best in the list on both scores, plus pharmacy.
2. SRM (96.9): strong engineering score, plus pharmacy.
3. Amrita (95.7): high on both scores, plus pharmacy.
4. Chandigarh University (91.0): solid on both, and the pharmacy points lift it above VIT.
5. Amity Noida (88.8): same pattern. Its lead comes partly from the 15 point pharmacy feature.

