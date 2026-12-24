# Project economics

A quarry can keep its old trucks, buy new ones, or build a conveyor. The conveyor costs
twenty times more today and almost nothing to run. Which one is cheaper over ten years?

```
python3 study.py
```

## What it does

- **Present worth, annual worth, future worth**: the same money seen from three angles.
- **Rate of return**: the interest rate at which a project just breaks even.
- **Incremental analysis**: the part most answers get wrong. The option with the highest
  rate of return is usually the small one, and a high rate on a small amount earns little.
  The method compares the extra money between options, step by step, and keeps the bigger
  option only when that extra money itself earns enough.
- **Inflation**: today's prices turned into the money actually paid, with the matching
  rate, so the two do not get mixed.
- **Decision trees**: when the future is not known, the average value of each branch.

## The result

The conveyor wins, and not because of its rate of return, which is the lowest of the three.
It wins because the extra two million earns more than the company's 14% minimum. The
report prints both numbers so the difference is visible.

## Tests

```
python3 -m unittest -v
```

The tests check the factors against sums done the long way, check that the capital
recovery and series factors undo each other, that a zero interest rate turns the formulas
into plain addition, that inflating both the cash flows and the rate cancels out exactly,
and that a small project with a high rate loses to a big one with a lower rate.

## Limits

Yearly compounding, one rate, no tax and no depreciation. Adding tax changes the numbers
but not the method.

MIT license.
