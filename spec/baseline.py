"""baseline.py: the no-AI extractor. Hand-written rules (regular expressions).

Why have it? An AI result only means something next to a simple baseline.
"The AI got 85%" is meaningless; "rules got 60%, AI got 85%" is a story.
Rules are fast, free and predictable, but break as soon as the wording changes.
"""

import re

from .schema import CarSpec


def _number(text):
    """'2,993 cc' -> 2993.0 ; '8.4 - 9.6' -> 9.6 (the highest)."""
    found = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.?\d*", text)]
    return max(found) if found else None


def _after(lines, label):
    """Value on the line right after an exact label line, e.g. 'Power' then '286 hp'."""
    for i, line in enumerate(lines[:-1]):
        if line.strip().lower() == label.lower():
            return lines[i + 1].strip()
    return None


def _lakh(amount, unit):
    value = float(amount.replace(",", ""))
    return round(value * 100 if unit.lower().startswith("cr") else value, 2)


def extract(text: str) -> CarSpec:
    lines = [l for l in text.splitlines() if l.strip()]
    spec = {}
    for label, field in (("Power", "power_hp"), ("Max Torque", "torque_nm"), ("Engine", "engine_cc"),
                         ("Seating", "seats"), ("Airbags", "airbags")):
        value = _after(lines, label)
        if value and (n := _number(value)) is not None:
            spec[field] = int(n) if field in ("engine_cc", "seats", "airbags") else n
    if fuel := _after(lines, "Fuel"):
        spec["fuel"] = [f.strip() for f in fuel.split(",") if f.strip()]
    if gearbox := _after(lines, "Transmission"):
        spec["gearbox"] = gearbox

    # Price: the first sentence that says "ex-showroom" and holds two rupee amounts.
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        if "ex-showroom" in sentence.lower():
            amounts = re.findall(r"₹\s?([\d.,]+)\s*(lakh|crore)", sentence, re.I)
            if len(amounts) >= 2:
                spec["price_low_lakh"] = _lakh(*amounts[0])
                spec["price_high_lakh"] = _lakh(*amounts[1])
                break

    if m := re.search(r"([\d,]{3,4})\s*-?\s*(?:litres|L)\b[^\n]{0,20}boot|boot[^\n]{0,40}?([\d,]{3,4})\s*-?\s*litres", text, re.I):
        spec["boot_litres"] = int((m[1] or m[2]).replace(",", ""))
    if m := re.search(r"([\d,]{4,5})\s*mm\s*(?:in\s+)?length|length\s*(?:of|is|:)\s*([\d,]{4,5})\s*mm", text, re.I):
        spec["length_mm"] = int((m[1] or m[2]).replace(",", ""))
    return CarSpec(**spec)
