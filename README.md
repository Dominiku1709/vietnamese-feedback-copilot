# Ticket Copilot — Vietnamese customer-feedback triage

Reads a customer comment, detects which product/service aspects it is about, routes it to the
right team(s), and flags it as high priority when any aspect is negative.
(Day 2 adds LLM reply drafting with RAG; Day 3 adds API, demo and Docker.)

## Data
[UIT-ViSFD](https://github.com/LuongPhan/UIT-ViSFD): 11,122 smartphone reviews from a Vietnamese
e-commerce site, 10 aspects × 3 polarities, official split 7,786 / 1,112 / 2,224.
Research use; the authors ask commercial users to contact them. Raw data is **not** committed.

Targets (multi-label, 11 sigmoid outputs): 10 aspects + `NEG` (any aspect negative).
`{OTHERS}` (off-topic) is not a target; a comment with no aspect goes to the general inbox.

| Aspects | Team |
|---|---|
| SER&ACC | CS/Logistics |
| BATTERY, PERFORMANCE, SCREEN, CAMERA, STORAGE, FEATURES | Tech support |
| PRICE | Sales |
| DESIGN, GENERAL | Product feedback |

Priority: **High** if `NEG`, else Normal.

## Metrics
| Level | Metric | Why |
|---|---|---|
| Component | aspect micro/macro-F1, NEG F1 | multi-label, imbalanced (STORAGE ≈ 1%) |
| Business | routing exact match, priority accuracy | did the ticket reach the right team(s) at the right priority |
| Business | **auto-route rate** = both correct | share of tickets needing no human fix |

## Reproduce
```bash
pip install -r requirements.txt          # + torch for PhoBERT
bash scripts/download_data.sh
python -m src.data report                 # runs/data_report.json
python -m src.data segment --segmenter vncorenlp   # needs Java; or --segmenter underthesea
python -m src.baseline --config configs/baseline.yaml
python -m src.train --config configs/phobert_noseg.yaml   # GPU
python -m src.train --config configs/phobert_seg.yaml     # GPU
python -m src.compare                     # runs/summary.md
python -m src.explain --run runs/<run> --model <model dir or model.joblib>
```
On Kaggle: `notebooks/kaggle_runner.ipynb` (GPU T4 x2, Internet on).

Every run writes `runs/<run_name>_seed<seed>/`: `config.yaml`, `env.json` (versions, GPU, git commit),
`metrics.json`, per-label CSVs, `*_errors.csv` (misrouted tickets, `pattern` column to fill by hand),
`*_error_summary.json` (error rate by length / stars / #aspects), probabilities (`*_probs.npy`).

## Controlled experiment
PhoBERT **with vs. without word segmentation**. `configs/phobert_seg.yaml` and
`configs/phobert_noseg.yaml` differ only in `data.segmenter`; same seed, hyper-parameters and test split.

## Results (test set)
| run | aspect micro-F1 | aspect macro-F1 | NEG F1 | routing exact | priority acc | auto-route |
|---|---|---|---|---|---|---|
| TF-IDF + LogReg (seed 42) | 0.8497 | 0.7727 | 0.8951 | 0.6434 | 0.8808 | 0.5760 |
| PhoBERT, no segmentation (seed 42) | 0.8747 | 0.7691 | 0.9085 | 0.6938 | 0.8961 | 0.6250 |
| PhoBERT, VnCoreNLP segmentation (seed 42) | **0.8951** | **0.7928** | **0.9168** | **0.7410** | **0.9051** | **0.6745** |

Source: `runs/summary.md` (built by `python -m src.compare` from `runs/*/metrics.json`). Threshold 0.5 for all labels.

## Layout
```
configs/   one YAML per experiment
scripts/   data download
src/       data.py routing.py baseline.py train.py evaluate.py explain.py compare.py runlog.py
runs/      committed run logs (no model weights)
notebooks/ Kaggle runner
docs/      report, diagrams (Day 3)
```
