"""A day at the lending desk, played out so the rules can be seen working."""
from datetime import date, timedelta
from library import *


def main():
    lib = Library()
    novel = lib.add(Book("B1", "The Blue Boat", "N. Harb"))
    atlas = lib.add(Reference("R1", "World Atlas"))
    film = lib.add(Dvd("D1", "The Long Walk"))
    weekly = lib.add(Magazine("M1", "Science Weekly"))
    guide = lib.add(Book("B2", "Birds of the Delta"))
    hana = lib.add(Member("1", "Hana"))
    omar = lib.add(Member("2", "Omar"))
    staff = lib.add(Staff("9", "Nabil"))

    day = date(2026, 3, 2)
    print(f"Monday {day}\n")

    for item, who in ((novel, hana), (film, hana), (weekly, omar)):
        loan = lib.borrow(item.id, who.id, day)
        print(f"  {who.name} borrows {item.title}, back by {loan.due}")

    for item, who in ((atlas, omar), (novel, omar)):
        try:
            lib.borrow(item.id, who.id, day)
        except LibraryError as e:
            print(f"  Refused: {e}")

    print(f"\n  Omar reserves the novel, position {lib.reserve(novel.id, omar.id)}")
    try:
        lib.renew(novel.id, day + timedelta(days=5))
    except LibraryError as e:
        print(f"  Refused: {e}")

    late = day + timedelta(days=20)
    print(f"\n{late}: the film is {(late - lib.open_loan(film.id).due).days} days late")
    fine = lib.give_back(film.id, late)
    print(f"  Hana is charged {fine}, and now owes {hana.owed}")

    print("\n  Everything still out and late:")
    for loan in lib.overdue(late):
        print(f"    {loan.item.title}, {loan.member.name}, {loan.days_late(late)} days")

    hana.charge(Money.pounds(9))
    try:
        lib.borrow(guide.id, hana.id, late)
    except LibraryError as e:
        print(f"\n  Refused: {e}")
    hana.pay(Money.pounds(12))
    print(f"  Hana pays 12.00 and now owes {hana.owed}")

    lib.give_back(novel.id, late)
    loan = lib.borrow(novel.id, omar.id, late)
    print(f"\n  The novel comes back and goes straight to Omar, due {loan.due}")
    print(f"  Nabil, who is staff, may hold {staff.max_items} items at once.")


if __name__ == "__main__":
    main()
