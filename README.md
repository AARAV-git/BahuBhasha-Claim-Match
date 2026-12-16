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
| 3 | Stories (`POST /api/cluster`) | The new message, then earlier story messages (normally already cached) | `live` |
| 4 | Evaluation (`make eval`) | The two sentences of each hand-written pair | `eval` |
| 5 | Manual live test (`pytest -m live`) | One word, "नमस्ते" | `live` (temporary database) |

- Cached text makes no call.
- HTTP 429 and server errors are retried, up to 6 attempts, and every attempt is logged.
- Threshold calibration, ranking and the dataset metrics use stored vectors and make no calls.
- Demo mode (`APP_MODE=demo`) makes no calls.

## How it works
message → Param 2 vector → cosine similarity against stored vectors → threshold for that language pair → number and negation checks → results

Stack: Python, FastAPI, NumPy, SQLite, and a plain HTML frontend.

## Evaluation
Data is split by source passage: **dev** sets the thresholds, **test** is used only for the scores.

| Metric (test, average over language pairs) | Score |
|---|---|
| Top-1 accuracy | _TO FILL_ |
| Top-5 accuracy | _TO FILL_ |
| Mean reciprocal rank | _TO FILL_ |
| Recall at threshold | _TO FILL_ |
| False-match rate | _TO FILL_ |

Full per-pair results: `results/eval.csv`. We also include 4 hand-written English–Hindi pairs (same, changed number, negation, same topic). This is a sanity check, too small to support a general claim.

## Run it
    pip install -r requirements.txt
    export PARAM_API_KEY=your_key      # never commit it
    make data embed calibrate eval
    make run                           # open http://localhost:8080
    make test                          # offline tests, no key needed

The API key works only during the event. Afterwards, already cached text still works.

## Limitations
- Number and negation checks are simple word lists covering only some languages.
- Devanagari input is assumed to be Hindi when choosing a threshold.
- IN22-Gen is clean translated text, so results on noisy or romanized messages may be lower. This is not yet measured.

## Credits
- **IN22-Gen** by AI4Bharat ([dataset](https://huggingface.co/datasets/ai4bharat/IN22-Gen)), CC BY 4.0. Gala et al., *IndicTrans2*, TMLR 2023.
- **Param 2 Embedding** by BharatGen.
- AI coding tools were used to write the code; none runs inside the product.

## Live demo
Optional: _add the link here or delete this section._
