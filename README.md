# BahuBhasha Claim Match
**Paste a message in an Indian language or English and find the same story told in other languages.**

## What the product does
The same message or claim spreads across India in many languages at once. A reply or fact-check written in Hindi or English is hard to find for someone who read it in Telugu or Odia, because word search cannot cross languages.

- **Match:** ranks stored sentences by meaning and marks each as "Same story" or "Related, not confirmed".
- **Stories:** groups the messages you add, so one story in several languages appears together.
- **Safety checks:** plain code rules (no AI) flag differing numbers, dates or negation.
- **Evaluation and Model calls:** pages that show measured accuracy and the call log.

It only finds and shows existing text. It does not write text or decide whether a claim is true.

## Every call to a model
The only model is **Param 2 Embedding** (`param2-embedding`). No LLM, other embedding model or re-ranker is used. All product calls go through `backend/clients/param_client.py` to `POST https://api-3cf4b59f.bharatgen.com/v1/embeddings`.

| # | When | Text sent | Logged purpose |
|---|---|---|---|
| 1 | Indexing (`make embed`) | Dataset sentences not yet cached, up to 32 per request | `index` |
| 2 | Match (`POST /api/search`) | The user's message | `live` |
| 3 | Stories (`POST /api/items`) | The new message, then earlier story messages (normally already cached) | `live` / `cluster` |
| 4 | Evaluation (`make eval`) | The two sentences of each hand-written pair | `eval` |
| 5 | Manual live test (`pytest -m live`) | One word, "नमस्ते" | `live` (temporary database) |

- Cached text makes no call.
- HTTP 429 and server errors are retried, up to 4 attempts, and every attempt is logged.
- Threshold calibration, ranking and the dataset metrics use stored vectors and make no calls.
- Demo mode (`APP_MODE=demo`) makes no calls.

## How it works
message → Param 2 vector → cosine similarity against stored vectors → threshold for that language pair → number and negation checks → results

Stack: Python, FastAPI, NumPy, SQLite, and React + Vite + TypeScript (served from FastAPI static files).

## Evaluation
Data is split by source passage: **dev** calibrates 506 language-pair thresholds, **test** is used only for the scores (`run_id=20261217-022107`).

| Metric (test, average over 506 language pairs) | Score |
|---|---|
| Top-1 accuracy | **96.95%** |
| Top-5 accuracy | **99.78%** |
| Mean reciprocal rank (MRR) | **0.9819** |
| Recall at threshold | **90.40%** |
| False-match rate | **7.74%** |

Full per-pair results: `results/eval.csv` and `results/eval_summary.json`.

### Hard-negative sanity check (15 hand-written pairs)
| Category | Pairs | Model only | Model + number/negation checks |
|---|---|---|---|
| `same` | 5 | 100.0% | 80.0% |
| `number` | 3 | 0.0% | **100.0%** |
| `negation` | 3 | 0.0% | **66.7%** |
| `romanized` | 2 | 100.0% | 100.0% |
| `same_topic` | 2 | 0.0% | 0.0% |

## Run it
    pip install -r requirements.txt
    export PARAM_API_KEY=your_key      # never commit it
    make data embed calibrate eval
    make run                           # open http://localhost:8080
    make test                          # offline tests, no key needed

The API key works only during the event. Afterwards, already cached text still works.

## Limitations
- Number and negation checks are simple word lists covering only some languages.
- When `Message language` is set to **Auto**, Unicode script detection chooses a script-group average threshold (Devanagari covers Hindi, Marathi, Nepali, Bodo, Dogri, Konkani, Maithili, Sanskrit, and Sindhi). Select the specific language in the dropdown for exact pair thresholds.
- IN22-Gen is clean translated text, so results on noisy or romanized messages may be lower. This is not yet measured.

## Credits
- **IN22-Gen** by AI4Bharat ([dataset](https://huggingface.co/datasets/ai4bharat/IN22-Gen)), CC BY 4.0. Gala et al., *IndicTrans2*, TMLR 2023.
- **Param 2 Embedding** by BharatGen.
- AI coding tools were used to write the code; none runs inside the product.

## Live demo
- Deployed on AWS ECS Express Mode (`ap-southeast-2`): https://ba-d848924d20314152801c6ea1225a15dc.ecs.ap-southeast-2.on.aws
