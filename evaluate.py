"""evaluate.py: score an extractor on every sample that has gold.

  .venv/bin/python evaluate.py --method rules          # free, instant
  .venv/bin/python evaluate.py --method ai --limit 10  # uses your Gemini key

AI answers are cached in results/cache/, so re-running costs nothing.
The free Gemini tier allows only a few requests a minute, hence --pause.
Writes results/<method>.json; copy the headline numbers into README.md.
"""

import argparse
import json
import os
import time
from pathlib import Path

from spec import baseline, llm
from spec.schema import CarSpec
from spec.score import compare, summary

parser = argparse.ArgumentParser()
parser.add_argument("--method", choices=["ai", "rules"], default="rules")
parser.add_argument("--limit", type=int, default=0, help="only the first N cars (0 = all)")
parser.add_argument("--pause", type=float, default=7.0, help="seconds between AI calls (free-tier limit)")
args = parser.parse_args()

golds = sorted(Path("gold").glob("*.json"))[: args.limit or None]
cache = Path("results/cache") / os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
cache.mkdir(parents=True, exist_ok=True)
results, rows = [], []

for path in golds:
    gold = json.loads(path.read_text())
    sample = Path("samples") / f"{path.stem}.txt"
    if not sample.exists():
        print("no sample for", path.stem, "- run scripts/make_samples.py")
        continue
    text = sample.read_text()
    if args.method == "rules":
        got = baseline.extract(text)
    elif (hit := cache / f"{path.stem}.json").exists():
        got = CarSpec.model_validate_json(hit.read_text())
    else:
        got = llm.extract(text)
        hit.write_text(got.model_dump_json(indent=1))
        time.sleep(args.pause)
    marks = compare(got, gold)
    results.append(marks)
    rows.append({"car": gold["car"], "marks": marks, "got": got.model_dump()})
    bad = [f for f, m in marks.items() if m != "right"]
    print(f"{gold['car'][:34]:34}  {sum(m == 'right' for m in marks.values())}/{len(marks)}  {', '.join(bad)}")

report = summary(results)
print(f"\n{args.method}: accuracy {report['accuracy']:.0%}, confidently wrong {report['wrong_rate']:.0%}, "
      f"{report['checked']} fields on {len(results)} cars")
for field, t in report["fields"].items():
    print(f"  {field:16} {t['right']:>3}/{t['of']:<3} wrong {t['wrong']}")
Path("results").mkdir(exist_ok=True)
Path(f"results/{args.method}.json").write_text(json.dumps({"summary": report, "cars": rows}, indent=1))
