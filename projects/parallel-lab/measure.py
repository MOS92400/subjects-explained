"""Measures the three ways of running the same work, and reports what it finds."""
from work import *

JOBS = 4
ARITHMETIC = [900000] * JOBS
WAITING = [0.25] * 8


def main():
    print(f"This machine reports {cores()} cores.\n")

    workers = max(2, cores())
    print(f"{JOBS} jobs of pure arithmetic, {workers} workers")
    _, plain = timed(one_core, ARITHMETIC)
    _, threaded = timed(with_threads, ARITHMETIC, workers)
    _, processed = timed(with_processes, ARITHMETIC, workers)
    print(f"  one core      {plain:>6.2f} s")
    print(f"  {workers} threads     {threaded:>6.2f} s   speed-up {plain / threaded:.2f}")
    print(f"  {workers} processes   {processed:>6.2f} s   speed-up {plain / processed:.2f}")
    print("  Threads do not help here. Python runs one thread of bytecode at a time,")
    print("  so arithmetic needs separate processes to use more than one core.")

    print("\nEight jobs that only wait")
    _, slow = timed(waiting_one_at_a_time, WAITING)
    _, fast = timed(waiting_with_threads, WAITING, 8)
    print(f"  one at a time {slow:>6.2f} s")
    print(f"  8 threads     {fast:>6.2f} s   speed-up {slow / fast:.2f}")
    print("  Threads do help here, because a waiting thread holds nothing up.")

    print("\nHow much faster it could ever get (Amdahl)")
    print(f"{'Serial part':<14}{'2':>8}{'4':>8}{'8':>8}{'64':>8}{'∞':>8}")
    for share in (0.0, 0.05, 0.25, 0.5):
        row = "".join(f"{amdahl(share, w):>8.2f}" for w in (2, 4, 8, 64))
        last = "∞" if share == 0 else f"{1 / share:.2f}"
        print(f"{share:<14.0%}{row}{last:>8}")
    print("  A quarter left serial caps everything at four times faster, whatever")
    print("  hardware is bought. The measured speed-up above says which row we are on.")
    real = plain / processed
    share = efficiency(real, workers)
    print(f"  Our {workers} processes gave {real:.2f}, which is "
          f"{share:.0%} of what {workers} cores could give.")
    if share > 1:
        print("  Over 100% means the measurement, not magic: one run of a short job")
        print("  is noisy. Run it a few times before believing any speed-up.")

    print("\nFour threads adding to one counter")
    tries = [race() for _ in range(5)]
    got, should = min(tries, key=lambda t: t[0])
    widened, should_w = race(each=2000, widen=True)
    lost = should - got
    print(f"  without a lock, worst of five runs: {got:,} of {should:,}" +
          (f", {lost:,} additions lost" if lost else ", nothing lost this time"))
    got, should = no_race()
    print(f"  with a lock:    {got:,} of {should:,}")
    print(f"  without a lock, switching on purpose: {widened:,} of {should_w:,}, "
          f"{should_w - widened:,} lost")
    print("  The plain run can come out right by luck, and that is what makes this")
    print("  bug hard: it passes on your machine and fails in production. The third")
    print("  line forces the thread to hand over between reading and writing, which")
    print("  is the same gap, just made wide enough to see every time.")

    print("\nCounting words in parallel")
    texts = ["the rain in the desert is rare and violent " * 300,
             "a dam holds the water back behind a wall " * 300,
             "the city covers the ground and the rain runs into the drains " * 300,
             "a contour map shows the height of the ground with lines " * 300]
    counts, took = timed(word_count, texts)
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:5]
    print(f"  {sum(counts.values()):,} words in {took:.2f} s: " +
          ", ".join(f"{w} {n}" for w, n in top))
    print("  Each piece is counted in its own process and the results are added up.")
    print("  Nothing is shared while the work runs, so no lock is needed anywhere.")


if __name__ == "__main__":
    main()
