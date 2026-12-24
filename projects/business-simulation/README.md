# Business simulation

How many desks should a bank branch open? Queueing formulas answer that only when the
arrivals and the service times follow neat distributions. Real ones do not, so businesses
simulate instead. This project builds the simulation from nothing.

```
python3 report.py
```

## What is inside

- **Random numbers**: exponential by inverse transform, triangular for "least, likely,
  most", normal by Box-Muller, and a weighted pick. Each one is six lines and readable.
- **Separate streams**: arrivals, service times and patience each have their own stream.
  If they shared one, adding a desk would also change the arrivals, and comparing two
  layouts would mean nothing.
- **A discrete event engine**: a heap of future events, pulled one at a time. Nothing is
  computed between events, because nothing happens between them.
- **Impatient customers**: a customer who has waited too long leaves. That changes the
  answer, because the queue partly empties itself.
- **Replications**: one simulated day proves nothing. Thirty days give a mean and a 95%
  interval, which is what a decision needs.
- **Monte Carlo**: the same idea on the yearly profit, with three uncertain inputs.

## What the report shows

Two desks cannot keep up with the work arriving. Each extra desk helps less than the one
before, and past the point where the wait is already short the new desk mostly sits idle.
The profit simulation makes the second point: the average looks comfortable, and the
chance of a loss is what the manager actually has to decide about.

## Tests

```
python3 -m unittest -v
```

The tests check the generators against their own definitions (an exponential with mean 4
averages 4, a triangular stays inside its ends, a normal has the spread it was given),
and the simulation against things that must be true: more desks never mean longer waits,
desk use is always a share between 0 and 1, impatient customers lose more and wait less,
the same seed gives the same day, and a confidence interval narrows as runs are added.

## Limits

One queue, identical desks, no lunch breaks, no customers who arrive together, and
arrivals at the same rate all day. Real branches have a morning rush. Adding it means
changing one line, the gap between arrivals.

MIT license.
