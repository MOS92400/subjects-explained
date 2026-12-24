"""Builds a table of orders, indexes it, and shows the planner choosing."""
import random
from planner import Table, plan, run, PAGE_ROWS
from btree import BTree

CITIES = ["Cairo", "Alexandria", "Giza", "Luxor", "Aswan", "Tanta"]


def build(n=20000, seed=4):
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        rows.append({"id": i,
                     "city": rng.choice(CITIES),
                     "total": round(rng.uniform(50, 5000), 2),
                     "day": rng.randrange(1, 366)})
    return Table("orders", rows)


def main():
    table = build()
    print(f"{len(table.rows):,} orders in {table.pages:,} pages of {PAGE_ROWS} rows\n")

    tree = table.add_index("id")
    table.add_index("city")
    table.add_index("day")
    print(f"The index on id holds {tree.count():,} keys and is {tree.height} levels deep.")
    print(f"That is why one row out of {len(table.rows):,} is found by reading "
          f"{tree.height} nodes.\n")

    print(f"{'Query':<34}{'Rows':>7}{'Scan':>7}{'Index':>9}{'Chosen':>8}")
    queries = [("one order by id", "id", 15437, None),
               ("orders on one day", "day", 200, None),
               ("orders in a week", "day", 200, 206),
               ("orders in one city", "city", "Luxor", None),
               ("orders in the first half year", "day", 1, 182)]
    for label, column, low, high in queries:
        rows, d = run(table, column, low, high)
        cost = "never" if d["index_cost"] == float("inf") else f"{d['index_cost']:,.0f}"
        print(f"{label:<34}{d['found']:>7,}{d['scan_cost']:>7,}{cost:>9}{d['chosen']:>8}")

    print("\nThe planner's reasoning, in its own words:")
    for label, column, low, high in (queries[0], queries[4]):
        d = plan(table, column, low, high)
        print(f"  {label}: {d['share']:.2%} of rows match, {d['why']}.")

    print("\nAn index is not free")
    print("  It takes space, it slows every insert, and the planner will ignore it")
    print("  when too many rows match. An index on a column holding six cities is")
    print("  worth little: a sixth of the table matches, and reading the table in")
    print("  order beats jumping to every sixth row.")

    print("\nThe same lookups without an index")
    found = sum(1 for r in table.rows if r["id"] == 15437)
    print(f"  Finding one order by reading every row: {len(table.rows):,} comparisons "
          f"for {found} result.")
    print(f"  With the index: {tree.height} nodes read.")


if __name__ == "__main__":
    main()
