# Car Spec Extractor

Turns messy car web pages and brochures into a clean spec sheet (price, power, torque, engine, fuel,
gearbox, seats, airbags, boot, length), then **measures how often it's right**.

Two extractors, one test:

| Extractor | How it works | Cost |
|---|---|---|
| Rules (baseline) | Hand-written patterns (regular expressions) | free, instant |
| AI | Google Gemini with *structured output*: it must answer in the exact `CarSpec` shape | free tier |

The test set is 77 premium cars sold in India (Autocar India model pages, read December 2026).

## Results so far

| Extractor | Fields right | Confidently wrong | Prices right |
|---|---|---|---|
| Rules | 77% (of 648 fields) | 0% | 7 of 71 |
| AI (Gemini) | *not run yet* | | |

The answer key (`gold/`) was made automatically and has **not yet been checked by hand**, so treat
these numbers as provisional. See NEXT_STEPS.md.

## Run it

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
cp .env.example .env                                   # paste your free Gemini key
.venv/bin/python scripts/make_samples.py               # builds samples/ (needs ~/chassis-code data)
.venv/bin/python evaluate.py --method rules
.venv/bin/python evaluate.py --method ai --limit 10
.venv/bin/python extract.py some-brochure.pdf          # any .pdf / .html / .txt
.venv/bin/python -m pytest -q                          # offline tests
```

## How the files fit

```
spec/schema.py    the CarSpec template every extractor fills; fields + tolerances
spec/read.py      .pdf / .html / .txt  ->  plain text
spec/baseline.py  rules extractor
spec/llm.py       Gemini extractor (swap AI provider here only)
spec/score.py     right / wrong / missed per field, then totals
evaluate.py       runs an extractor over every gold file, prints the table, saves results/
extract.py        one file in, spec sheet out
scripts/make_samples.py   builds samples/ and the first draft of gold/
```

"Confidently wrong" matters more than "missed": an empty box tells you to look it up, but a wrong
number gets believed.
