# Campus Q&A: cited answers, fully on device

## Run (model download time depends on your internet)
1. Install Ollama from https://ollama.com and Python 3.10+
2. `ollama pull qwen2.5:1.5b && ollama pull all-minilm`
3. `pip install -r requirements.txt`
4. Put the public PDF (40+ pages) here as `document.pdf`
5. `streamlit run app.py` (hybrid search: `MODE=hybrid streamlit run app.py`)

## Evaluate
`MODE=keyword python evaluate.py run`, then `MODE=hybrid python evaluate.py run`.
Mark `correct` and `made_up` (0/1) by hand, then `python evaluate.py report results_keyword.csv`.
A correct "NOT IN DOCUMENT" on an unanswerable question counts as correct.

## Results (fill from your runs)
| Search | Accuracy | Made up | Avg seconds | Model memory |
|---|---|---|---|---|
| keyword | | | | |
| hybrid | | | | |

## Three worst failures and next fix
1.
2.
3.

## University fit score (`python score.py`)
40% NIRF university score (overall institutional strength), 45% NIRF engineering score
(technical base to adopt AI), 15% in pharmacy top 100 (several disciplines with their own data).
Limits: secondary copy of NIRF 2026; no data on budget or buying intent; private/deemed status
should be checked; MAHE's engineering score is that of its Manipal Institute of Technology.

### Why these five are on top
1. BITS Pilani (98.8): near the best in the list on both scores, plus pharmacy.
2. SRM (96.9): strong engineering score, plus pharmacy.
3. Amrita (95.7): high on both scores, plus pharmacy.
4. Chandigarh University (91.0): solid on both, and the pharmacy points lift it above VIT.
5. Amity Noida (88.8): same pattern. Its lead comes partly from the 15 point pharmacy feature.
