"""Does the test suite actually catch mistakes? This puts bugs in on purpose.

Each mutant is one small change to shipping.py, the kind a tired programmer makes.
The suite should fail on every one. A mutant that survives shows a gap in the tests.
"""
import importlib
import io
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).parent
SOURCE = (HERE / "shipping.py").read_text()

MUTANTS = [
    ("off by one on the weight limit", "if weight_kg > MAX_WEIGHT", "if weight_kg >= MAX_WEIGHT"),
    ("oversize test turned around", "self.sides[2] > 100", "self.sides[2] >= 100"),
    ("volumetric divisor changed", "/ 5000", "/ 6000"),
    ("max swapped for min", "max(self.weight, self.volumetric_weight)",
     "min(self.weight, self.volumetric_weight)"),
    ("free shipping at the wrong side", "order_value >= FREE_OVER", "order_value > FREE_OVER"),
    ("express applied to the wrong number", "cost *= 1.75", "cost *= 1.57"),
    ("insurance floor removed", "max(15.0, order_value * 0.01)", "order_value * 0.01"),
    ("base price changed", "25.0 + 12.0 * weight", "25.0 + 11.0 * weight"),
    ("oversize surcharge dropped", "cost += 60.0", "cost += 0.0"),
    ("express delivery days not halved", "plain // 2", "plain"),
    ("free shipping allowed abroad", 'zone in ("local", "national")', "True"),
    ("rounding removed", "return round(cost, 2)", "return cost"),
]


def run_suite():
    """Runs the tests quietly and says whether they all passed."""
    for name in list(sys.modules):
        if name in ("shipping", "test_shipping"):
            del sys.modules[name]
    tests = unittest.defaultTestLoader.loadTestsFromName("test_shipping")
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(tests)
    return result.wasSuccessful()


def main():
    sys.path.insert(0, str(HERE))
    if not run_suite():
        print("The tests fail on the real code. Fix that first.")
        return 1

    print(f"{len(MUTANTS)} mutants, one bug each.\n")
    survivors = []
    try:
        for name, before, after in MUTANTS:
            if before not in SOURCE:
                print(f"  SKIPPED  {name}: the code no longer contains that line")
                continue
            (HERE / "shipping.py").write_text(SOURCE.replace(before, after, 1))
            caught = not run_suite()
            print(f"  {'caught ' if caught else 'SURVIVED'}  {name}")
            if not caught:
                survivors.append(name)
    finally:
        (HERE / "shipping.py").write_text(SOURCE)

    score = (len(MUTANTS) - len(survivors)) / len(MUTANTS)
    print(f"\nMutation score: {score:.0%}")
    if survivors:
        print("These bugs would reach production. Write a test for each:")
        for s in survivors:
            print(f"  - {s}")
    else:
        print("Every planted bug was caught.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
