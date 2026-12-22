"""Offline tests: no internet, no API key. Run: .venv/bin/python -m pytest -q"""

from spec import baseline
from spec.read import html_to_text
from spec.schema import CarSpec
from spec.score import compare, summary

PAGE = """X5 Specifications
Engine
2993 cc - 2998 cc
Fuel
Diesel, Petrol
Transmission
Torque Converter
Seating
5
Power
286 hp
Max Torque
650 Nm
Airbags
8
BMW X5 prices in India start from ₹96.90 lakh and go up to ₹1.13 crore, ex-showroom.
Dimensions are 4,922 mm in length. It has a boot of 650 litres.
"""


def test_rules_read_the_spec_card():
    s = baseline.extract(PAGE)
    assert (s.engine_cc, s.seats, s.power_hp, s.torque_nm, s.airbags) == (2998, 5, 286, 650, 8)
    assert s.fuel == ["Diesel", "Petrol"] and s.gearbox == "Torque Converter"


def test_rules_convert_crore_to_lakh():
    s = baseline.extract(PAGE)
    assert s.price_low_lakh == 96.9 and s.price_high_lakh == 113.0


def test_rules_read_length_and_boot():
    s = baseline.extract(PAGE)
    assert s.length_mm == 4922 and s.boot_litres == 650


def test_missing_facts_stay_empty():
    s = baseline.extract("A car page that says nothing useful.")
    assert s == CarSpec()


def test_html_keeps_only_visible_text():
    assert html_to_text("<p>Power</p><script>var x=1</script><b>286&nbsp;hp</b>") == "Power\n286 hp"


def test_scoring_right_wrong_missed_and_price_tolerance():
    got = CarSpec(price_low_lakh=97.5, power_hp=300, fuel=["petrol"])
    gold = {"price_low_lakh": 96.9, "power_hp": 286, "fuel": ["Petrol"], "seats": 5}
    marks = compare(got, gold)
    assert marks == {"price_low_lakh": "right", "power_hp": "wrong", "fuel": "right", "seats": "missed"}
    report = summary([marks])
    assert report["accuracy"] == 0.5 and report["wrong_rate"] == 0.25
