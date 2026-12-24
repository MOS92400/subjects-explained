"""The code under test: a shipping price calculator for an online shop.

It is written the way real code is written, with awkward rules and edge cases,
so the tests have something real to catch.
"""

ZONES = {"local": 1.0, "national": 1.8, "regional": 3.2, "world": 5.5}
FREE_OVER = 2000.0
MAX_WEIGHT = 30.0


class Parcel:
    def __init__(self, weight_kg, length_cm, width_cm, height_cm):
        for name, value in (("weight", weight_kg), ("length", length_cm),
                            ("width", width_cm), ("height", height_cm)):
            if not isinstance(value, (int, float)) or value != value:
                raise TypeError(f"The {name} must be a number.")
            if value <= 0:
                raise ValueError(f"The {name} must be above zero.")
        if weight_kg > MAX_WEIGHT:
            raise ValueError(f"We cannot ship more than {MAX_WEIGHT} kg in one parcel.")
        self.weight = float(weight_kg)
        self.sides = sorted([float(length_cm), float(width_cm), float(height_cm)])

    @property
    def volumetric_weight(self):
        """Big light boxes are charged by the space they take, not their weight."""
        return self.sides[0] * self.sides[1] * self.sides[2] / 5000

    @property
    def chargeable_weight(self):
        return max(self.weight, self.volumetric_weight)

    @property
    def is_oversized(self):
        """The longest side over a metre, or the three sides over two metres."""
        return self.sides[2] > 100 or sum(self.sides) > 200


def price(parcel, zone, order_value=0.0, express=False, insured=False):
    """What the customer pays to have this parcel delivered."""
    if zone not in ZONES:
        raise ValueError(f"Unknown zone: {zone}")
    if order_value < 0:
        raise ValueError("An order value cannot be negative.")

    weight = parcel.chargeable_weight
    base = 25.0 + 12.0 * weight          # First kilo included in the 25.
    cost = base * ZONES[zone]

    if parcel.is_oversized:
        cost += 60.0

    if express:
        cost *= 1.75

    if insured:
        cost += max(15.0, order_value * 0.01)

    # Free shipping on big orders, but not for express, and not abroad.
    if order_value >= FREE_OVER and not express and zone in ("local", "national"):
        cost = 0.0 if not insured else max(15.0, order_value * 0.01)

    return round(cost, 2)


def days(zone, express=False):
    plain = {"local": 2, "national": 4, "regional": 7, "world": 14}[zone]
    return max(1, plain // 2) if express else plain
