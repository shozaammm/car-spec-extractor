"""schema.py: the one shape every extractor must return.

Think of it as the spec sheet template: every car page, brochure or PDF gets
boiled down to these same boxes. A box that the source doesn't mention stays
None. Guessing is worse than leaving it empty.
"""

from pydantic import BaseModel, Field

# The fields we score. Order = order shown in reports.
FIELDS = ["price_low_lakh", "price_high_lakh", "power_hp", "torque_nm", "engine_cc",
          "fuel", "gearbox", "seats", "airbags", "boot_litres", "length_mm"]

# How close a number must be to count as right (fraction of the true value).
# Prices move a little between sources; everything else should be exact.
TOLERANCE = {"price_low_lakh": 0.02, "price_high_lakh": 0.02}


class CarSpec(BaseModel):
    price_low_lakh: float | None = Field(None, description="Lowest EX-SHOWROOM price in India, in lakh rupees. 1 crore = 100 lakh. Not on-road price.")
    price_high_lakh: float | None = Field(None, description="Highest EX-SHOWROOM price in India, in lakh rupees.")
    power_hp: float | None = Field(None, description="Peak power in hp/bhp/PS. If a range is given, the highest.")
    torque_nm: float | None = Field(None, description="Peak torque in Nm. If a range is given, the highest.")
    engine_cc: int | None = Field(None, description="Engine displacement in cc. If a range, the largest. None for electric cars.")
    fuel: list[str] = Field(default_factory=list, description="Fuel types, e.g. ['Petrol', 'Diesel', 'Electric'].")
    gearbox: str | None = Field(None, description="Gearbox type as written, e.g. 'Torque Converter', 'DCT', 'Automatic'.")
    seats: int | None = Field(None, description="Number of seats.")
    airbags: int | None = Field(None, description="Number of airbags.")
    boot_litres: int | None = Field(None, description="Boot space in litres with seats up.")
    length_mm: int | None = Field(None, description="Overall length in mm.")
