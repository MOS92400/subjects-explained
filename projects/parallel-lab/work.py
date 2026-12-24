"""Work to run in parallel, and the three ways Python can run it.

Threads, processes and one core. The same job in each, so the difference is
visible rather than claimed.
"""
import math
import os
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def count_primes(limit):
    """Pure arithmetic: the processor never waits for anything."""
    if limit < 2:
        return 0
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for n in range(2, int(limit ** 0.5) + 1):
        if sieve[n]:
            sieve[n * n::n] = bytearray(len(sieve[n * n::n]))
    return sum(sieve)


def crunch(rounds):
    """A loop of real arithmetic, the kind that keeps a core busy.

    The sieve above is mostly memory work, so it finishes before the cost of
    starting a process is paid back. This one is slow enough to measure.
    """
    total = 0.0
    for i in range(1, rounds + 1):
        total += math.sqrt(i) * math.sin(i)
    return round(total, 6)


def slow_lookup(seconds):
    """Waiting, the way a network call or a disk read waits."""
    time.sleep(seconds)
    return seconds


def chunk(items, pieces):
    """Splits work into roughly equal pieces, one per worker."""
    if pieces < 1:
        raise ValueError("There must be at least one piece.")
    size, extra = divmod(len(items), pieces)
    out, start = [], 0
    for i in range(pieces):
        end = start + size + (1 if i < extra else 0)
        if start < end:
            out.append(items[start:end])
        start = end
    return out


def timed(fn, *args, **kwargs):
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    return result, time.perf_counter() - start


def one_core(jobs):
    return [crunch(n) for n in jobs]


def with_threads(jobs, workers=4):
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(crunch, jobs))


def with_processes(jobs, workers=4):
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(crunch, jobs))


def waiting_one_at_a_time(waits):
    return [slow_lookup(w) for w in waits]


def waiting_with_threads(waits, workers=8):
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(slow_lookup, waits))


# ---------- how much faster can it possibly get ----------

def amdahl(serial_share, workers):
    """The best speed-up possible when part of the job cannot be split.

    If a tenth of the work is serial, ten machines cannot make it ten times faster.
    """
    if not 0 <= serial_share <= 1:
        raise ValueError("The serial share is between 0 and 1.")
    if workers < 1:
        raise ValueError("There is at least one worker.")
    return 1 / (serial_share + (1 - serial_share) / workers)


def efficiency(speedup, workers):
    """Speed-up per worker. Below about 0.7, the extra workers are being wasted."""
    return speedup / workers


# ---------- what goes wrong when work is shared ----------

class Counter:
    """A counter that two threads can break, kept here to show the bug."""

    def __init__(self):
        self.value = 0

    def add_unsafely(self, times, widen=False):
        for _ in range(times):
            # Reading, adding and writing are three steps. A thread can be
            # interrupted between them, and then one of the two additions is lost.
            current = self.value
            current += 1
            if widen:
                # The window between reading and writing is real but very short,
                # so a short run can finish without ever being interrupted and
                # look correct. sleep(0) hands the processor over on purpose,
                # which makes the bug show every time instead of now and then.
                time.sleep(0)
            self.value = current


class SafeCounter:
    def __init__(self):
        self.value = 0
        self.lock = threading.Lock()

    def add(self, times):
        for _ in range(times):
            with self.lock:
                self.value += 1


def race(threads=4, each=50000, widen=False):
    """Runs the broken counter and returns what it got against what it should be."""
    counter = Counter()
    workers = [threading.Thread(target=counter.add_unsafely, args=(each, widen))
               for _ in range(threads)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    return counter.value, threads * each


def no_race(threads=4, each=50000):
    counter = SafeCounter()
    workers = [threading.Thread(target=counter.add, args=(each,)) for _ in range(threads)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    return counter.value, threads * each


# ---------- map and reduce ----------

def count_words(text):
    out = {}
    for word in text.lower().split():
        word = word.strip(".,!?;:\"'()")
        if word:
            out[word] = out.get(word, 0) + 1
    return out


def merge(parts):
    out = {}
    for part in parts:
        for word, n in part.items():
            out[word] = out.get(word, 0) + n
    return out


def word_count(texts, workers=4):
    """Map each piece in its own process, then reduce the results into one."""
    with ProcessPoolExecutor(workers) as pool:
        return merge(pool.map(count_words, texts))


def cores():
    return os.cpu_count() or 1
