# BahuBhasha Claim Match

**Paste a message in an Indian language or English and find the same story told in other languages.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-AWS%20ECS-0b7a5f?style=flat-square)](https://ba-d848924d20314152801c6ea1225a15dc.ecs.ap-southeast-2.on.aws)
[![Model](https://img.shields.io/badge/Model-Param%202%20Embedding-252b8f?style=flat-square)](#every-call-to-a-model)
[![Dataset](https://img.shields.io/badge/Dataset-IN22--Gen%20(23%20Languages)-f5a600?style=flat-square)](#evaluation)
[![No LLMs](https://img.shields.io/badge/LLMs-None%20Used-5a5d82?style=flat-square)](#what-the-product-does)

> **Live Demo:** https://ba-d848924d20314152801c6ea1225a15dc.ecs.ap-southeast-2.on.aws  
> *(Hosted on AWS ECS Express Mode · `ap-southeast-2`)*

---

## What the product does

The same message or claim spreads across India in many languages at once. A reply or fact-check written in Hindi or English is hard to find for someone who read it in Telugu or Odia, because word search cannot cross languages.

- **Match:** Ranks stored sentences by meaning and marks each as `Same story` or `Below threshold / flagged`.
- **Stories:** Groups the messages you add, so one story in several languages appears together.
- **Safety checks:** Plain code rules (no AI) flag differing numbers, dates, or negation words.
- **Evaluation & Model calls:** Pages showing measured 23×23 accuracy, hard-negative checks, failure cases, and the live call log.

> It only finds and shows existing text. It **never** writes text or decides whether a claim is true.

---

## How it works

```text
message ─► Param 2 vector ─► cosine similarity (in-memory) ─► per-pair threshold ─► number & negation checks ─► ranked matches
```

**Stack:** Python · FastAPI · NumPy · SQLite · React + Vite + TypeScript (served from FastAPI static files)

---

## Every call to a model

The **only** AI model used is **Param 2 Embedding** (`param2-embedding`). No LLM, other embedding model, or re-ranker is used. All model calls go through `backend/clients/param_client.py` to `POST https://api-3cf4b59f.bharatgen.com/v1/embeddings`.

| # | When | Text sent | Logged purpose |
|---|---|---|---|
| 1 | Indexing (`make embed`) | Dataset sentences not yet cached, up to 32 per request | `index` |
| 2 | Match (`POST /api/search`) | The user's message | `live` |
| 3 | Stories (`POST /api/items`) | The new message, then earlier story messages (normally already cached) | `live` / `cluster` |
| 4 | Evaluation (`make eval`) | The two sentences of each hand-written pair | `eval` |
| 5 | Manual live test (`pytest -m live`) | One word, `"नमस्ते"` | `live` (temporary database) |

- Cached text makes **no** network call.
- HTTP `429` and server errors are retried (up to 4 attempts), and every attempt is logged.
- Threshold calibration, ranking, and dataset metrics use stored vectors and make no API calls.
- Demo mode (`APP_MODE=demo`) makes no external API calls.

---

## Evaluation

Data is split by source passage: **dev** calibrates 506 language-pair thresholds, **test** is used only for the scores (`run_id=20261217-022107`).

| Metric (test, average over 506 language pairs) | Score |
|---|---|
| Top-1 accuracy | **96.95%** |
| Top-5 accuracy | **99.78%** |
| Mean reciprocal rank (MRR) | **0.9819** |
| Recall at threshold | **90.40%** |
| False-match rate | **7.74%** |

Full per-pair results: [`results/eval.csv`](results/eval.csv) and [`results/eval_summary.json`](results/eval_summary.json).

### Hard-negative sanity check (15 hand-written pairs)

| Category | Pairs | Model only | Model + number/negation checks |
|---|---|---|---|
| `same` | 5 | 100.0% | 80.0% |
| `number` | 3 | 0.0% | **100.0%** |
| `negation` | 3 | 0.0% | **66.7%** |
| `romanized` | 2 | 100.0% | 100.0% |
| `same_topic` | 2 | 0.0% | 0.0% |

---

## Run locally

```bash
pip install -r requirements.txt
export PARAM_API_KEY=your_key      # never commit it
make data embed calibrate eval
make frontend                      # build React UI into frontend/dist
make run                           # open http://localhost:8080
make test                          # offline tests, no key needed
```

The API key works only during the event. Afterwards, already cached text and demo mode still work.

---

## Limitations

- Number and negation checks are simple word lists covering only some languages.
- When `Message language` is set to **Auto**, Unicode script detection chooses a script-group average threshold (Devanagari covers Hindi, Marathi, Nepali, Bodo, Dogri, Konkani, Maithili, Sanskrit, and Sindhi). Select the specific language in the dropdown for exact pair thresholds.
- IN22-Gen is clean translated text, so results on noisy or romanized social-media messages may be lower.

---

## Credits

- **IN22-Gen** by AI4Bharat ([dataset](https://huggingface.co/datasets/ai4bharat/IN22-Gen)), CC BY 4.0. Gala et al., *IndicTrans2*, TMLR 2023.
- **Param 2 Embedding** by BharatGen.
- AI coding tools were used to write the code; none runs inside the product.
