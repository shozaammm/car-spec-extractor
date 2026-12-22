# Notes for any AI assistant working on this repo

Owner: a beginner learning AI engineering. Explain changes in plain words with car analogies;
the owner makes the decisions, the assistant writes the code.

## Rules
- Never guess a spec. Missing in the source = None. Scoring punishes "wrong" more than "missed".
- Never overwrite a gold file with `"checked_by_hand": true`.
- `samples/` and `results/cache/` hold third-party page text: keep them git-ignored, never publish.
- No secrets in git: the key lives only in `.env`.
- No employer names or work data anywhere in this repo.
- Any change to `spec/schema.py` fields must be mirrored in `scripts/make_samples.py` (gold) and `spec/score.py` if needed.
- After every change: `.venv/bin/python -m pytest -q` and `.venv/bin/python evaluate.py --method rules`;
  if the rules accuracy changes, say so and update the README table.
- Results in the README must come from a real run, never be typed in by hand or rounded up.

## Where things are
See README.md "How the files fit". The plan is NEXT_STEPS.md: work the first unticked box.
Data source: `~/chassis-code` (sister project) holds the saved pages in `data/india/`.
