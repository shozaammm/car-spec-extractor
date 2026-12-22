# Next steps (do them in order)

Each step is small. Tick it off here when done, and commit.

## 1. Get the AI running (15 min)
- [ ] Get a free key at https://aistudio.google.com/apikey, then `cp .env.example .env` and paste it.
- [ ] `.venv/bin/python extract.py samples/bmw_x5.txt` should print a filled spec sheet.
  If it says the model isn't found, put a current flash model name in `GEMINI_MODEL` in `.env`.
- [ ] `.venv/bin/python evaluate.py --method ai --limit 10`, then all 77 (about 10 min with the pause).
- [ ] Put the AI row into the README results table.

## 2. Check the answer key by hand (the most valuable step, 1–2 h)
gold/ was copied from another program, so it has mistakes. Known example: the BMW X5 gold says
286 hp (the diesel), but the page also lists a 381 hp petrol, and the schema asks for the highest.
- [ ] For each gold file: open its `source` link, fix any wrong value, set `"checked_by_hand": true`.
      `make_samples.py` will never overwrite a file marked true.
- [ ] Start with the cars where rules and AI disagree (compare `results/rules.json` and `results/ai.json`).
- [ ] Re-run both evaluations and update the README.

## 3. Add real brochures (the PDF part)
- [ ] Download 5–10 official brochure PDFs from brand India websites (public, no login).
- [ ] Put them in `brochures/` (git-ignore the PDFs, commit only their gold JSON).
- [ ] Teach `evaluate.py` to also look in `brochures/` (each `x.pdf` pairs with `gold/x.json`).
- [ ] Expect rules to collapse on PDFs and the AI to hold up: that contrast is the headline.

## 4. Make it look like a product
- [ ] Small web page (Streamlit is easiest): drop a PDF, see the spec sheet, with each value's source line.
- [ ] Ask the AI to also return the sentence it took each value from ("evidence"), and show it.
- [ ] Publish the repo on GitHub with the results table and one screenshot.

## Ideas for later
- Cost and speed per page (tokens, seconds) next to accuracy.
- Try a second model (Groq Llama or Claude) through a new function in `spec/llm.py` and compare.
- Feed the cleaned specs into Chassis Code so its price table updates itself.
