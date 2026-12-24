import unittest
from datetime import date, timedelta
from library import *

DAY = date(2026, 3, 2)


class Cash(unittest.TestCase):
    def test_money_is_kept_in_cents(self):
        self.assertEqual(Money.pounds(2.35), Money(235))
        self.assertEqual(Money(100) + Money(250), Money(350))

    def test_the_float_problem_does_not_happen(self):
        total = Money(0)
        for _ in range(10):
            total = total + Money.pounds(0.1)
        self.assertEqual(total, Money.pounds(1))

    def test_half_a_cent_is_refused(self):
        with self.assertRaises(ValueError):
            Money(10.5)


class Kinds(unittest.TestCase):
    def test_each_kind_has_its_own_loan_length_and_fine(self):
        self.assertEqual(Book("1", "A").due_date(DAY), DAY + timedelta(days=21))
        self.assertEqual(Dvd("2", "B").due_date(DAY), DAY + timedelta(days=7))
        self.assertEqual(Dvd("2", "B").fine_for(3), Money(300))
        self.assertEqual(Book("1", "A").fine_for(3), Money(60))

    def test_returning_early_is_never_a_fine(self):
        self.assertEqual(Book("1", "A").fine_for(-4), Money(0))

    def test_an_item_needs_an_id_and_a_title(self):
        with self.assertRaises(ValueError):
            Book("", "A")
        with self.assertRaises(ValueError):
            Book("1", "   ")


class Borrowing(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.book = self.lib.add(Book("B1", "The Blue Boat"))
        self.film = self.lib.add(Dvd("D1", "The Long Walk"))
        self.atlas = self.lib.add(Reference("R1", "Atlas"))
        self.hana = self.lib.add(Member("1", "Hana"))
        self.omar = self.lib.add(Member("2", "Omar"))

    def test_borrowing_sets_a_due_date(self):
        loan = self.lib.borrow("B1", "1", DAY)
        self.assertEqual(loan.due, DAY + timedelta(days=21))
        self.assertEqual(len(self.lib.loans_of("1")), 1)

    def test_the_same_item_cannot_go_out_twice(self):
        self.lib.borrow("B1", "1", DAY)
        with self.assertRaises(LibraryError):
            self.lib.borrow("B1", "2", DAY)

    def test_a_reference_item_never_leaves(self):
        with self.assertRaises(LibraryError):
            self.lib.borrow("R1", "1", DAY)

    def test_an_unknown_item_or_member_is_refused(self):
        with self.assertRaises(LibraryError):
            self.lib.borrow("X9", "1", DAY)
        with self.assertRaises(LibraryError):
            self.lib.borrow("B1", "X9", DAY)

    def test_a_member_cannot_hold_more_than_the_limit(self):
        for n in range(Member.max_items):
            self.lib.add(Book(f"N{n}", f"Book {n}"))
            self.lib.borrow(f"N{n}", "1", DAY)
        with self.assertRaises(LibraryError):
            self.lib.borrow("B1", "1", DAY)

    def test_staff_may_hold_more(self):
        staff = self.lib.add(Staff("9", "Nabil"))
        self.assertGreater(staff.max_items, Member.max_items)
        for n in range(Member.max_items + 1):
            self.lib.add(Book(f"S{n}", f"Book {n}"))
            self.lib.borrow(f"S{n}", "9", DAY)
        self.assertEqual(len(self.lib.loans_of("9")), Member.max_items + 1)

    def test_a_big_fine_blocks_borrowing(self):
        self.hana.charge(Money.pounds(12))
        with self.assertRaises(LibraryError):
            self.lib.borrow("B1", "1", DAY)
        self.hana.pay(Money.pounds(5))
        self.lib.borrow("B1", "1", DAY)         # under the limit again

    def test_staff_are_not_blocked_by_a_fine(self):
        staff = self.lib.add(Staff("9", "Nabil"))
        staff.charge(Money.pounds(40))
        self.lib.borrow("B1", "9", DAY)


class Returning(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.lib.add(Dvd("D1", "The Long Walk"))
        self.hana = self.lib.add(Member("1", "Hana"))
        self.lib.borrow("D1", "1", DAY)

    def test_on_time_costs_nothing(self):
        self.assertEqual(self.lib.give_back("D1", DAY + timedelta(days=7)), Money(0))
        self.assertEqual(self.hana.owed, Money(0))

    def test_late_costs_a_pound_a_day(self):
        fine = self.lib.give_back("D1", DAY + timedelta(days=10))
        self.assertEqual(fine, Money(300))
        self.assertEqual(self.hana.owed, Money(300))

    def test_an_item_that_is_not_out_cannot_come_back(self):
        self.lib.give_back("D1", DAY + timedelta(days=3))
        with self.assertRaises(LibraryError):
            self.lib.give_back("D1", DAY + timedelta(days=4))

    def test_paying_more_than_is_owed_is_refused(self):
        self.lib.give_back("D1", DAY + timedelta(days=9))
        with self.assertRaises(ValueError):
            self.hana.pay(Money.pounds(50))
        self.assertEqual(self.hana.pay(Money(200)), Money(0))


class Renewing(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.lib.add(Book("B1", "The Blue Boat"))
        self.lib.add(Magazine("M1", "Weekly"))
        self.lib.add(Member("1", "Hana"))
        self.lib.add(Member("2", "Omar"))

    def test_a_book_can_be_renewed_twice(self):
        self.lib.borrow("B1", "1", DAY)
        self.assertEqual(self.lib.renew("B1", DAY + timedelta(days=1)),
                         DAY + timedelta(days=42))
        self.lib.renew("B1", DAY + timedelta(days=2))
        with self.assertRaises(LibraryError):
            self.lib.renew("B1", DAY + timedelta(days=3))

    def test_a_magazine_cannot_be_renewed_at_all(self):
        self.lib.borrow("M1", "1", DAY)
        with self.assertRaises(LibraryError):
            self.lib.renew("M1", DAY)

    def test_a_late_item_cannot_be_renewed(self):
        self.lib.borrow("B1", "1", DAY)
        with self.assertRaises(LibraryError):
            self.lib.renew("B1", DAY + timedelta(days=30))

    def test_a_waiting_reader_stops_a_renewal(self):
        self.lib.borrow("B1", "1", DAY)
        self.lib.reserve("B1", "2")
        with self.assertRaises(LibraryError):
            self.lib.renew("B1", DAY + timedelta(days=1))


class Reserving(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.lib.add(Book("B1", "The Blue Boat"))
        for i, name in ((1, "Hana"), (2, "Omar"), (3, "Lina")):
            self.lib.add(Member(str(i), name))

    def test_the_queue_keeps_its_order(self):
        self.assertEqual(self.lib.reserve("B1", "2"), 1)
        self.assertEqual(self.lib.reserve("B1", "3"), 2)

    def test_nobody_queues_twice(self):
        self.lib.reserve("B1", "2")
        with self.assertRaises(LibraryError):
            self.lib.reserve("B1", "2")

    def test_the_first_in_the_queue_gets_it(self):
        self.lib.borrow("B1", "1", DAY)
        self.lib.reserve("B1", "2")
        self.lib.reserve("B1", "3")
        self.lib.give_back("B1", DAY + timedelta(days=5))
        with self.assertRaises(LibraryError):
            self.lib.borrow("B1", "3", DAY + timedelta(days=5))
        loan = self.lib.borrow("B1", "2", DAY + timedelta(days=5))
        self.assertEqual(loan.member.name, "Omar")
        # Omar has taken his turn, so Lina is now first.
        self.lib.give_back("B1", DAY + timedelta(days=6))
        self.lib.borrow("B1", "3", DAY + timedelta(days=6))


class TheWholeLibrary(unittest.TestCase):
    def test_nothing_is_registered_twice(self):
        lib = Library()
        lib.add(Book("B1", "A"))
        with self.assertRaises(LibraryError):
            lib.add(Book("B1", "Another"))

    def test_the_overdue_list_holds_only_what_is_late_and_still_out(self):
        lib = Library()
        lib.add(Book("B1", "A"))
        lib.add(Dvd("D1", "B"))
        lib.add(Member("1", "Hana"))
        lib.borrow("B1", "1", DAY)
        lib.borrow("D1", "1", DAY)
        later = DAY + timedelta(days=10)
        self.assertEqual([l.item.id for l in lib.overdue(later)], ["D1"])
        lib.give_back("D1", later)
        self.assertEqual(lib.overdue(later), [])


if __name__ == "__main__":
    unittest.main()
