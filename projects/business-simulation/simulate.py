"""Discrete event simulation of a service business, written from scratch.

Nothing is imported but the standard library, so every step is visible: the
random numbers, the event list, the queue, and the statistics at the end.
"""
import heapq
import math
import random


# ---------- random numbers ----------

class Stream:
    """One stream of random numbers. Separate streams keep experiments comparable.

    If arrivals and service times share a stream, changing the number of desks
    changes the arrivals too, and the comparison stops meaning anything.
    """

    def __init__(self, seed):
        self.rng = random.Random(seed)

    def uniform(self, a, b):
        return a + (b - a) * self.rng.random()

    def exponential(self, mean):
        """Gaps between events that happen at random, by inverse transform."""
        if mean <= 0:
            raise ValueError("The mean must be above zero.")
        return -mean * math.log(1 - self.rng.random())

    def triangular(self, low, mode, high):
        """Used when all anyone can say is: least, most likely, most."""
        if not low <= mode <= high or low == high:
            raise ValueError("Give low <= mode <= high, with low below high.")
        u = self.rng.random()
        cut = (mode - low) / (high - low)
        if u < cut:
            return low + math.sqrt(u * (high - low) * (mode - low))
        return high - math.sqrt((1 - u) * (high - low) * (high - mode))

    def normal(self, mean, sd):
        """Box-Muller, so the whole generator is visible here."""
        u1 = max(1e-12, self.rng.random())
        return mean + sd * math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * self.rng.random())

    def pick(self, choices):
        """Picks one of (weight, value) pairs."""
        total = sum(w for w, _ in choices)
        u = self.rng.random() * total
        for w, value in choices:
            u -= w
            if u <= 0:
                return value
        return choices[-1][1]


# ---------- the simulation ----------

class Branch:
    """A bank branch: customers arrive, wait in one line, and are served.

    Time is in minutes from opening.
    """

    def __init__(self, desks, arrivals_per_hour, service_minutes, hours=8, seed=1,
                 patience=None):
        if desks < 1:
            raise ValueError("A branch needs at least one desk.")
        self.desks = desks
        self.gap = 60 / arrivals_per_hour
        self.service = service_minutes
        self.close = hours * 60
        self.patience = patience        # Minutes a customer waits before leaving.
        self.arrive_stream = Stream(seed)
        self.serve_stream = Stream(seed + 10000)
        self.patience_stream = Stream(seed + 20000)

    def run(self):
        events = []                     # (time, order, kind, customer)
        order = 0
        heapq.heappush(events, (self.arrive_stream.exponential(self.gap), 0, "arrive", None))
        queue = []
        free = self.desks
        waits, served, lost = [], 0, 0
        busy_time, last, queue_area = 0.0, 0.0, 0.0
        longest_queue = 0

        while events:
            time, _, kind, who = heapq.heappop(events)
            # Everything that was true since the last event was true for this long.
            busy_time += (self.desks - free) * (time - last)
            queue_area += len(queue) * (time - last)
            last = time

            if kind == "arrive":
                if time < self.close:
                    order += 1
                    heapq.heappush(events,
                                   (time + self.arrive_stream.exponential(self.gap), order,
                                    "arrive", None))
                    if free:
                        free -= 1
                        waits.append(0.0)
                        served += 1
                        order += 1
                        heapq.heappush(events, (time + self.next_service(), order, "leave", None))
                    else:
                        queue.append(time)
                        longest_queue = max(longest_queue, len(queue))
                        if self.patience is not None:
                            order += 1
                            give_up = self.patience_stream.exponential(self.patience)
                            heapq.heappush(events, (time + give_up, order, "give_up", time))
            elif kind == "give_up":
                if who in queue:
                    queue.remove(who)
                    lost += 1
            else:                        # leave
                free += 1
                if queue:
                    came = queue.pop(0)
                    free -= 1
                    waits.append(time - came)
                    served += 1
                    order += 1
                    heapq.heappush(events, (time + self.next_service(), order, "leave", None))

        span = max(last, self.close)
        return {
            "served": served,
            "lost": lost,
            "average_wait": sum(waits) / len(waits) if waits else 0.0,
            "longest_wait": max(waits) if waits else 0.0,
            "waited_over_5": sum(1 for w in waits if w > 5) / len(waits) if waits else 0.0,
            "desk_use": busy_time / (self.desks * span),
            "average_queue": queue_area / span,
            "longest_queue": longest_queue,
            "closed_at": last,
        }

    def next_service(self):
        low, mode, high = self.service
        return self.serve_stream.triangular(low, mode, high)


# ---------- reading the results ----------

def replicate(make, runs=30):
    """One run tells you almost nothing. Run it many times and look at the spread."""
    out = {}
    for seed in range(1, runs + 1):
        for key, value in make(seed).run().items():
            out.setdefault(key, []).append(value)
    return out


def summary(values):
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"mean": mean, "sd": 0.0, "low": mean, "high": mean}
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    # 95% interval, t for a large sample. With 30 runs it is close enough.
    half = 1.96 * sd / math.sqrt(n)
    return {"mean": mean, "sd": sd, "low": mean - half, "high": mean + half}


def monte_carlo(seed=7, runs=20000):
    """Will the branch make money next year? Three uncertain numbers, many draws."""
    s = Stream(seed)
    results = []
    for _ in range(runs):
        customers = s.normal(42000, 6000)
        fee = s.triangular(14, 18, 25)
        costs = s.pick([(0.5, 620000), (0.3, 700000), (0.2, 820000)])
        results.append(customers * fee - costs)
    results.sort()
    return {
        "average": sum(results) / runs,
        "chance_of_loss": sum(1 for r in results if r < 0) / runs,
        "worst_5_percent": results[int(0.05 * runs)],
        "best_5_percent": results[int(0.95 * runs)],
    }
