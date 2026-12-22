"""score.py: compare an extracted CarSpec with the hand-checked answer (gold).

Per field, three outcomes:
  right  - matches gold (numbers within TOLERANCE, text case-insensitive)
  wrong  - gave a value, but not the gold one (the worst: confidently wrong)
  missed - left it empty although gold has a value
Fields gold doesn't have are skipped: we can't mark what we don't know.
"""

from .schema import FIELDS, TOLERANCE, CarSpec


def _same(field, got, want):
    if isinstance(want, list):
        return sorted(g.lower() for g in got) == sorted(w.lower() for w in want)
    if isinstance(want, str):
        return str(got).strip().lower() == want.strip().lower()
    return abs(float(got) - float(want)) <= TOLERANCE.get(field, 0) * abs(float(want)) + 1e-9


def compare(got: CarSpec, gold: dict) -> dict:
    """-> {field: 'right' | 'wrong' | 'missed'} for every field gold knows."""
    result = {}
    for field in FIELDS:
        want = gold.get(field)
        if want in (None, [], ""):
            continue
        value = getattr(got, field)
        if value in (None, [], ""):
            result[field] = "missed"
        else:
            result[field] = "right" if _same(field, value, want) else "wrong"
    return result


def summary(results: list[dict]) -> dict:
    """Many compare() outputs -> accuracy per field and overall."""
    table = {}
    for field in FIELDS:
        marks = [r[field] for r in results if field in r]
        if marks:
            table[field] = {"right": marks.count("right"), "wrong": marks.count("wrong"),
                            "missed": marks.count("missed"), "of": len(marks)}
    total = sum(t["of"] for t in table.values())
    right = sum(t["right"] for t in table.values())
    wrong = sum(t["wrong"] for t in table.values())
    return {"fields": table, "accuracy": round(right / total, 3) if total else 0,
            "wrong_rate": round(wrong / total, 3) if total else 0, "checked": total}
