# EXP-001B-AI operating instructions

This pipeline produces morphology-only AI observations from the blinded EXP-001B packet. It does not identify plants or other objects and does not infer function, meaning, language, origin, provenance, historical transmission, or decipherment.

The pipeline never merges into canonical `experiments/EXP-001B/visual_annotations.csv`. Reconciliation writes only inside `experiments/EXP-001B-AI/`.

## Setup

Install the pinned project requirements and set the local module path:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH='src;.'
```

This project expects `OPENAI_API_KEY` to already be available in the shell environment. On this machine, the user has it configured as a Windows environment variable. Do not commit or print the key.

Pass the model explicitly with `--model`. Use a current vision-capable OpenAI model available to your API account. In the examples below, `GPT 5.6 Sol` is a human-readable placeholder; replace it with the exact API model identifier available to the account.

## Run only the 12 herbal rows first

Always preview the selected IDs without an API call:

```powershell
.venv\Scripts\python.exe scripts\run_exp001b_ai_review.py --herbal-only --dry-run --model "GPT 5.6 Sol"
```

Then run the bounded herbal review:

```powershell
.venv\Scripts\python.exe scripts\run_exp001b_ai_review.py --herbal-only --model "GPT 5.6 Sol"
```

The reviewer script refuses an unbounded invocation. Use `--review-id R001` for one row or `--limit 1` for a smoke test. It fails before sending requests when `OPENAI_API_KEY` is missing. It sends each local PNG as a base64 data URL and sends no Currier, section, hand, quire, transcription text, or prior classification.

## Audit, skeptic pass, and reconcile

```powershell
.venv\Scripts\python.exe scripts\audit_exp001b_ai_reviews.py
.venv\Scripts\python.exe scripts\run_exp001b_ai_skeptic.py --herbal-only --model "GPT 5.6 Sol"
.venv\Scripts\python.exe scripts\reconcile_exp001b_ai_reviews.py
.venv\Scripts\python.exe -m pytest -q
```

Stop if the audit rejects any row. Inspect `audit_report.json` and preserve the raw response. Do not edit a rejected response into apparent compliance without recording a new prompt/model run.

The skeptic receives the same image and the morphology-only review, not imported sampling metadata. It flags over-interpretation, prohibited guesses, counting uncertainty, non-allowed classes, and excessive confidence. Reconciliation retains disagreements, lowers confidence or marks conflict when required, and never changes the original AI review.

## Cost and scope controls

- `--dry-run` makes no API request.
- `--review-id` selects one queued review ID.
- `--limit N` bounds the number of queued rows.
- `--herbal-only` selects exactly the 12 herbal comparison IDs using the private mapping locally; those labels are not added to the prompt.
- With no selector, reviewer and skeptic scripts refuse to run.
- Do not run the remaining/full queue until the herbal pilot is generated, audited, reconciled, and reviewed for failure patterns.

No accepted direct botanical mapping is claimed. The default output is visible morphology, not taxonomy.
