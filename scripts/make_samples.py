"""make_samples.py: build the test set from pages Chassis Code already saved.

Input : ~/chassis-code/data/india/*.json   (Autocar India model pages, saved Dec 2026)
        ~/chassis-code/docs/data/cars.json  (facts that Chassis Code's parser read from the same pages)
Output: samples/<car>.txt  the visible text of each page (NOT committed: it's their content)
        gold/<car>.json    the answer key (facts only, committed)

Important: gold starts as "auto" (from another program), so "checked_by_hand" is false.
A field is only kept if its value can actually be found in the visible text,
otherwise no extractor could ever get it right. Hand-checking gold is step 1 in NEXT_STEPS.md.

Run:  .venv/bin/python scripts/make_samples.py
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from spec.read import html_to_text  # noqa: E402

CHASSIS = Path.home() / "chassis-code"
ROOT = Path(__file__).resolve().parent.parent


def num(text):
    found = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.?\d*", str(text))]
    return max(found) if found else None


def shown(value, text):
    """Is this number written in the text, with or without thousands commas?"""
    n = float(value)
    forms = {f"{n:g}", f"{n:,.0f}" if n.is_integer() else f"{n:g}", f"{n:.2f}"}
    return any(re.search(rf"(?<![\d.]){re.escape(f)}(?![\d])", text) for f in forms)


def price_shown(lakh, text):
    return shown(lakh, text) if lakh < 100 else shown(lakh / 100, text)


def gold_for(india, text):
    g = {}
    if india.get("low") and price_shown(india["low"], text):
        g["price_low_lakh"] = india["low"]
    if india.get("high") and price_shown(india["high"], text):
        g["price_high_lakh"] = india["high"]
    for key, field in (("power", "power_hp"), ("torque", "torque_nm"), ("engine", "engine_cc"),
                       ("seats", "seats"), ("airbags", "airbags")):
        if india.get(key) and (n := num(india[key])) is not None and shown(n, text):
            g[field] = int(n) if field in ("engine_cc", "seats", "airbags") else n
    if india.get("fuel"):
        g["fuel"] = [f.strip() for f in india["fuel"].split(",")]
    if india.get("gearbox") and india["gearbox"] in text:
        g["gearbox"] = india["gearbox"]
    if india.get("boot") and shown(india["boot"], text):
        g["boot_litres"] = india["boot"]
    length = num(india.get("more", {}).get("Length", ""))
    if length and shown(length, text):
        g["length_mm"] = int(length)
    return g


def main():
    cars = json.loads((CHASSIS / "docs/data/cars.json").read_text())["cars"]
    by_source = {c["india"]["source"].rsplit("/cars/", 1)[1].replace("/", "_"): c
                 for c in cars if c.get("india")}
    (ROOT / "samples").mkdir(exist_ok=True)
    made = 0
    for page in sorted((CHASSIS / "data/india").glob("*.json")):
        car = by_source.get(page.stem)
        if not car:
            continue
        text = html_to_text(json.loads(page.read_text())["html"])
        (ROOT / "samples" / f"{page.stem}.txt").write_text(text)
        gold = {"car": car["title"], "source": car["india"]["source"], "read_on": car["india"]["checked"],
                "checked_by_hand": False, **gold_for(car["india"], text)}
        out = ROOT / "gold" / f"{page.stem}.json"
        if out.exists() and json.loads(out.read_text()).get("checked_by_hand"):
            continue                     # never overwrite gold you've already checked by hand
        out.write_text(json.dumps(gold, indent=1, ensure_ascii=False) + "\n")
        made += 1
    print(f"samples: {len(list((ROOT / 'samples').glob('*.txt')))}  gold written: {made}")


if __name__ == "__main__":
    main()
