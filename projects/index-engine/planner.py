"""A tiny query planner: it decides how to answer a query, and why.

This is the part of a database that surprises people. The same query can run in
a millisecond or a minute depending on a decision made here.
"""
import math
from btree import BTree

PAGE_ROWS = 50          # Rows that fit in one page of disk.
RANDOM_COST = 4.0       # Reading a scattered page costs more than a neighbouring one.


class Table:
    def __init__(self, name, rows):
        self.name = name
        self.rows = rows
        self.indexes = {}

    def add_index(self, column, order=16):
        tree = BTree(order)
        for i, row in enumerate(self.rows):
            tree.add(row[column], i)
        self.indexes[column] = tree
        return tree

    @property
    def pages(self):
        return max(1, math.ceil(len(self.rows) / PAGE_ROWS))

    def spread(self, column):
        """How many different values a column holds. The planner lives on this."""
        return len({row[column] for row in self.rows}) or 1


def selectivity(table, column, low, high=None):
    """The share of rows a condition is expected to keep."""
    if high is None:
        return 1 / table.spread(column)
    values = sorted(row[column] for row in table.rows)
    if not values:
        return 0.0
    kept = sum(1 for v in values if low <= v <= high)
    return kept / len(values)


def plan(table, column, low, high=None):
    """Compares reading everything with using the index, and picks the cheaper."""
    share = selectivity(table, column, low, high)
    expected = share * len(table.rows)

    scan_cost = table.pages                      # Every page, in order: cheap per page.
    if column in table.indexes:
        tree = table.indexes[column]
        # Walk down the tree, then fetch each matching row from a scattered page.
        index_cost = tree.height + expected * RANDOM_COST
    else:
        index_cost = float("inf")

    use_index = index_cost < scan_cost
    return {
        "column": column,
        "share": share,
        "expected_rows": expected,
        "scan_cost": scan_cost,
        "index_cost": index_cost,
        "chosen": "index" if use_index else "scan",
        "why": ("few enough rows match that jumping to them beats reading the table"
                if use_index else
                "so many rows match that reading the whole table in order is cheaper"),
    }


def run(table, column, low, high=None):
    """Answers the query the way the plan says, and reports what it did."""
    decision = plan(table, column, low, high)
    if decision["chosen"] == "index":
        tree = table.indexes[column]
        before = tree.nodes_read
        ids = tree.find(low) if high is None else tree.range(low, high)
        decision["nodes_read"] = tree.nodes_read - before
        rows = [table.rows[i] for i in sorted(ids)]
    else:
        decision["nodes_read"] = table.pages
        rows = [r for r in table.rows
                if (r[column] == low if high is None else low <= r[column] <= high)]
    decision["found"] = len(rows)
    return rows, decision
