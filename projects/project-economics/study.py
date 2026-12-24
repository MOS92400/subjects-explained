"""Three ways to move sand at a quarry. Which one costs least over ten years?"""
from economics import *

MARA = 0.14          # The company will not accept less than 14%.
YEARS = 10

# Each option: what it costs today, what it costs to run, what it brings in,
# how much the running cost grows each year, and what it is worth at the end.
OPTIONS = {
    "Keep the old trucks": dict(buy=0, run=420000, earn=600000, growth=35000, resale=20000),
    "Buy new trucks":      dict(buy=900000, run=250000, earn=640000, growth=12000, resale=180000),
    "Build a conveyor":    dict(buy=2100000, run=90000, earn=700000, growth=4000, resale=300000),
}


def flows(buy, run, earn, growth, resale):
    out = [-buy] + [earn - run - growth * (t - 1) for t in range(1, YEARS + 1)]
    out[-1] += resale
    return out


def main():
    print(f"Minimum acceptable rate: {MARA:.0%} over {YEARS} years\n")
    print(f"{'Option':<22}{'Present worth':>15}{'Annual worth':>15}{'Rate of return':>16}")
    table = []
    for name, spec in OPTIONS.items():
        f = flows(**spec)
        r = rate_of_return(f)
        table.append((name, f))
        print(f"{name:<22}{present_worth(MARA, f):>15,.0f}{annual_worth(MARA, f):>15,.0f}"
              f"{(f'{r:.1%}' if r else 'none'):>16}")

    print("\nThe highest rate of return is not the answer. Compare the extra money:")
    winner, steps = incremental_choice(table, MARA)
    for small, big, rate, keep in steps:
        word = "worth it" if keep else "not worth it"
        shown = f"{rate:.1%}" if rate is not None else "no rate"
        print(f"  {small} -> {big}: the extra money earns {shown}, {word}")
    print(f"\nChoose: {winner}")

    print("\nWith 12% inflation")
    market = (1 + MARA) * 1.12 - 1
    print(f"  If prices rise 12% a year, a {MARA:.0%} real return needs {market:.1%} in money terms.")
    for name, f in table:
        print(f"  {name:<22}{present_worth(market, with_inflation(f, 0.12)):>15,.0f}")
    print("  The ranking holds: inflation raises both the costs and the rate.")

    print("\nOne more decision: the quarry may close in three years")
    tree = {"choose": [
        ("Build the conveyor now", 2100000,
         {"chance": [(0.7, 3400000), (0.3, 900000)]}),
        ("Wait and rent for a year", 180000,
         {"chance": [(0.7, {"choose": [("Build then", 2250000, 3100000)]}), (0.3, 250000)]}),
    ]}
    value, choice = decision_tree(tree)
    print(f"  Best choice: {choice}, worth {value:,.0f} on average.")
    print("  Waiting avoids building something the quarry may not need, but it costs")
    print("  rent now and a higher price later. Here those costs outweigh the risk,")
    print("  and the gap is small enough that a change in the 70% would flip it.")


if __name__ == "__main__":
    main()
