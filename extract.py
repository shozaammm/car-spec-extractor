"""extract.py: pull the spec sheet out of one file.

  .venv/bin/python extract.py samples/bmw_x5.txt            # AI (needs GEMINI_API_KEY in .env)
  .venv/bin/python extract.py brochure.pdf --method rules   # no AI, no key needed
"""

import argparse
import json

from spec import baseline, llm
from spec.read import read_any

parser = argparse.ArgumentParser()
parser.add_argument("file")
parser.add_argument("--method", choices=["ai", "rules"], default="ai")
args = parser.parse_args()

text = read_any(args.file)
spec = (llm.extract if args.method == "ai" else baseline.extract)(text)
print(json.dumps(spec.model_dump(), indent=1, ensure_ascii=False))
