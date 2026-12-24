"""Engineering project economics: comparing projects that pay out over years.

A machine that costs more today can be the cheaper one over ten years. These
functions do the arithmetic an engineer needs to show that, or to show the opposite.
"""


def check_rate(i):
    if i <= -1:
        raise ValueError("An interest rate of -100% or less has no meaning.")


def check_years(n):
    if n <= 0 or n != int(n):
        raise ValueError("The number of years must be a whole number above zero.")


def present_worth(i, flows):
    """Value today of a list of cash flows, flows[0] being today."""
    check_rate(i)
    return sum(f / (1 + i) ** t for t, f in enumerate(flows))


def future_worth(i, flows):
    check_rate(i)
    n = len(flows) - 1
    return present_worth(i, flows) * (1 + i) ** n


def capital_recovery(i, p, n):
    """The A/P factor: a loan of p turned into n equal yearly payments."""
    check_rate(i)
    check_years(n)
    if i == 0:
        return p / n
    return p * i * (1 + i) ** n / ((1 + i) ** n - 1)


def annual_worth(i, flows):
    """The same value as the present worth, spread evenly over the years."""
    n = len(flows) - 1
    return capital_recovery(i, present_worth(i, flows), n)


def series_present_worth(i, a, n):
    """The P/A factor: what n equal yearly amounts of a are worth today."""
    check_rate(i)
    check_years(n)
    if i == 0:
        return a * n
    return a * ((1 + i) ** n - 1) / (i * (1 + i) ** n)


def gradient_present_worth(i, g, n):
    """An amount that grows by g every year, starting at 0 in year 1."""
    check_rate(i)
    check_years(n)
    if i == 0:
        return g * n * (n - 1) / 2
    return g / i * (((1 + i) ** n - 1) / (i * (1 + i) ** n) - n / (1 + i) ** n)


def rate_of_return(flows, low=0.0, high=5.0):
    """The rate at which the present worth is zero.

    Only rates from 0 upward are searched. A project that never returns what it
    cost does have a negative root, but calling that a rate of return is
    misleading, so this returns None instead.
    """
    a = present_worth(low, flows)
    b = present_worth(high, flows)
    if a * b > 0:
        return None
    for _ in range(300):
        mid = (low + high) / 2
        if present_worth(low, flows) * present_worth(mid, flows) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def incremental_choice(options, mara):
    """Picks between projects by looking at the extra money, one step at a time.

    `options` is a list of (name, flows). This is the method a textbook insists on:
    the project with the highest rate of return is often not the right choice,
    because a small project can have a high rate and still earn very little.
    """
    # An option passes if it earns the minimum rate, or, when it needs no money
    # today and so has no rate at all, if it is worth something at that rate.
    def passes(f):
        r = rate_of_return(f)
        return r >= mara if r is not None else present_worth(mara, f) > 0
    valid = [(n, f) for n, f in options if passes(f)]
    if not valid:
        return None, []
    # Order by how much is spent today, cheapest first.
    valid.sort(key=lambda x: -x[1][0])
    steps = []
    best = valid[0]
    for name, flows in valid[1:]:
        extra = [b - a for a, b in zip(best[1], flows)]
        r = rate_of_return(extra)
        keep = r is not None and r >= mara
        steps.append((best[0], name, r, keep))
        if keep:
            best = (name, flows)
    return best[0], steps


def with_inflation(flows, inflation):
    """Turns today's prices into the money actually paid in each future year."""
    check_rate(inflation)
    return [f * (1 + inflation) ** t for t, f in enumerate(flows)]


def real_rate(market, inflation):
    """Strips inflation out of an interest rate (the Fisher relation)."""
    check_rate(market)
    check_rate(inflation)
    return (1 + market) / (1 + inflation) - 1


def decision_tree(node):
    """Expected value of a tree of chances and choices.

    A node is a number, or {"chance": [(probability, node), ...]},
    or {"choose": [(name, cost, node), ...]}.
    """
    if isinstance(node, (int, float)):
        return float(node), None
    if "chance" in node:
        total = sum(p for p, _ in node["chance"])
        if abs(total - 1) > 1e-9:
            raise ValueError(f"The chances must add up to 1, not {total}.")
        return sum(p * decision_tree(n)[0] for p, n in node["chance"]), None
    if "choose" in node:
        best = max(((name, -cost + decision_tree(n)[0]) for name, cost, n in node["choose"]),
                   key=lambda x: x[1])
        return best[1], best[0]
    raise ValueError("A node is a number, a chance, or a choice.")
