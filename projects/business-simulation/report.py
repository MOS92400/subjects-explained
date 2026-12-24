"""How many desks should the branch open? The simulation answers."""
from simulate import *

ARRIVALS = 28          # customers an hour
SERVICE = (3, 6, 14)   # minutes: quickest, usual, slowest
PATIENCE = 12          # a customer waits about this long before leaving


def main():
    print(f"{ARRIVALS} customers an hour, service {SERVICE[0]}-{SERVICE[2]} minutes "
          f"(usually {SERVICE[1]}), 8 hours.\n")
    load = ARRIVALS * sum(SERVICE) / 3 / 60
    print(f"The work arriving needs {load:.2f} desks just to keep up, so three desks are")
    print("already close to the edge. Below that the queue only stops growing because")
    print("customers give up and leave.\n")
    print(f"{'Desks':<7}{'Average wait':>14}{'Waited > 5 min':>16}{'Desk use':>11}{'Lost':>8}")
    best = None
    for desks in range(2, 7):
        runs = replicate(lambda seed, d=desks: Branch(d, ARRIVALS, SERVICE, seed=seed,
                                                      patience=PATIENCE))
        wait = summary(runs["average_wait"])
        use = summary(runs["desk_use"])
        over = summary(runs["waited_over_5"])
        lost = summary(runs["lost"])
        print(f"{desks:<7}{wait['mean']:>8.1f} min{over['mean']:>15.0%}"
              f"{use['mean']:>11.0%}{lost['mean']:>8.1f}")
        if best is None and wait["mean"] < 5:
            best = (desks, wait)

    if best:
        desks, wait = best
        print(f"\nWith {desks} desks the average wait is {wait['mean']:.1f} minutes, and over "
              f"30 days\nit stays between {wait['low']:.1f} and {wait['high']:.1f} minutes "
              f"19 times out of 20.")
    print("Read the lost column, not the wait. With two desks the wait looks almost")
    print("reasonable, but only because a hundred customers a day walk out. Past four")
    print("desks each new one buys little: the queue is short and the desk sits idle.")

    print("\nWill the branch make money next year?")
    m = monte_carlo()
    print(f"  On average: {m['average']:>12,.0f}")
    print(f"  Chance of a loss: {m['chance_of_loss']:.1%}")
    print(f"  A bad year (worst 5%): {m['worst_5_percent']:,.0f}")
    print(f"  A good year (best 5%): {m['best_5_percent']:,.0f}")
    print("  The average alone hides the risk. The spread is what the manager needs.")


if __name__ == "__main__":
    main()
