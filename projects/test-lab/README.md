# Test lab

A shipping price calculator, and the tests that hold it down. The code is the small part.
The point of the project is the testing: how the tests are designed, whether they reach
every line, and whether they would actually catch a bug.

```
python3 -m unittest -v     # the tests
python3 coverage.py        # which lines the tests reach
python3 mutants.py         # whether the tests catch real mistakes
```

## How the tests are designed

The test file is split by technique, so you can see what each one is for:

- **Equivalence partitions**: one case per group of inputs that should behave alike. A
  weight of 5 and a weight of 7 test the same thing, so one of them is enough.
- **Boundary values**: the values just below, at, and just above each limit. Almost every
  real bug lives here. Is exactly 30 kg allowed? Is free shipping at 2000 or above it?
- **Decision table**: all eight combinations of the three switches that change the price,
  because the rules interact. A big order is free, unless it is express, unless it is
  abroad.
- **Paths**: one test per branch, so no line is left unvisited.
- **Arithmetic**: a few prices worked out by hand, so a change in a formula is noticed.

## Coverage, and why it is not enough

`coverage.py` traces the test run and prints which lines never ran. It uses nothing but
the standard library, in about forty lines, so the idea behind coverage tools is visible.

Full coverage proves only that a line ran. A test that runs a line and checks nothing
scores exactly the same as a good one.

## Mutation testing, which is the real check

`mutants.py` puts twelve bugs into the code on purpose, one at a time: an off-by-one on
the weight limit, a `max` turned into a `min`, the oversize surcharge dropped, free
shipping allowed abroad. For each one it runs the suite again. If the tests still pass,
that bug would reach production, and the mutant is reported as a survivor.

This suite catches all twelve. The file restores the original code afterwards, even if
the run is interrupted.

## Limits

One module, no database, no network, no interface. Those need other techniques:
integration tests, fakes, and tests that drive the browser.

MIT license.
