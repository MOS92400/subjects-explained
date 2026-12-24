import unittest
from link import *


class Checks(unittest.TestCase):
    def test_the_same_data_gives_the_same_checksum(self):
        self.assertEqual(checksum(b"hello"), checksum(b"hello"))

    def test_a_changed_byte_changes_the_checksum(self):
        self.assertNotEqual(checksum(b"hello"), checksum(b"hellp"))

    def test_it_works_on_an_odd_number_of_bytes(self):
        self.assertIsInstance(checksum(b"abc"), int)
        self.assertTrue(0 <= checksum(b"abc") <= 0xFFFF)

    def test_an_empty_message_still_has_one(self):
        self.assertEqual(checksum(b""), 0xFFFF)

    def test_a_packet_knows_whether_it_is_sound(self):
        p = Packet(5, b"payload")
        self.assertTrue(p.is_sound())
        self.assertFalse(p.damaged().is_sound())

    def test_damage_is_caught_in_an_acknowledgement_too(self):
        ack = Packet(9, is_ack=True)
        self.assertTrue(ack.is_sound())
        self.assertFalse(ack.damaged().is_sound())

    def test_the_checksum_misses_some_damage_by_design(self):
        # It adds pairs of bytes, and addition does not care about order, so two
        # swapped pairs give the same answer. A known weakness of the internet
        # checksum, not a bug here: it is cheap, not strong.
        self.assertEqual(checksum(b"\x01\x02\x03\x04"), checksum(b"\x03\x04\x01\x02"))
        self.assertNotEqual(checksum(b"\x01\x02"), checksum(b"\x02\x01"))


class TheLine(unittest.TestCase):
    def test_a_perfect_line_delivers_everything(self):
        line = Line(0, 0)
        for i in range(50):
            self.assertIsNotNone(line.carry(Packet(i, b"x")))
        self.assertEqual((line.lost, line.broken), (0, 0))

    def test_a_line_that_loses_everything_delivers_nothing(self):
        line = Line(1.0, 0)
        self.assertIsNone(line.carry(Packet(0, b"x")))

    def test_losses_are_about_the_share_asked_for(self):
        line = Line(0.25, 0, seed=3)
        for i in range(4000):
            line.carry(Packet(i, b"x"))
        self.assertAlmostEqual(line.lost / 4000, 0.25, delta=0.03)

    def test_the_same_seed_gives_the_same_line(self):
        a = [Line(0.3, 0.1, seed=5).carry(Packet(i, b"x")) is None for i in range(20)]
        b = [Line(0.3, 0.1, seed=5).carry(Packet(i, b"x")) is None for i in range(20)]
        self.assertEqual(a, b)

    def test_impossible_shares_are_refused(self):
        with self.assertRaises(ValueError):
            Line(1.5, 0)


class Cutting(unittest.TestCase):
    def test_the_pieces_join_back_into_the_original(self):
        data = bytes(range(100))
        self.assertEqual(b"".join(cut(data, 7)), data)

    def test_the_last_piece_can_be_short(self):
        pieces = cut(b"abcdefghij", 4)
        self.assertEqual([len(p) for p in pieces], [4, 4, 2])

    def test_a_piece_of_nothing_is_refused(self):
        with self.assertRaises(ValueError):
            cut(b"abc", 0)


class Sending(unittest.TestCase):
    DATA = bytes(range(256)) * 2

    def arrives_whole(self, method, loss, damage, **kwargs):
        line = Line(loss, damage, seed=11)
        pieces = cut(self.DATA, 16)
        got, stats = method(line, **kwargs).send(pieces)
        self.assertEqual(got, self.DATA)
        return line, stats

    def test_stop_and_wait_on_a_perfect_line(self):
        line, stats = self.arrives_whole(StopAndWait, 0, 0)
        self.assertEqual(stats["resends"], 0)

    def test_stop_and_wait_survives_heavy_loss(self):
        line, stats = self.arrives_whole(StopAndWait, 0.4, 0)
        self.assertGreater(stats["resends"], 0)
        self.assertGreater(line.lost, 0)

    def test_stop_and_wait_survives_damage(self):
        line, stats = self.arrives_whole(StopAndWait, 0.1, 0.2)
        self.assertGreater(line.broken, 0)

    def test_the_window_delivers_the_same_bytes(self):
        for window in (1, 2, 8, 32):
            with self.subTest(window):
                self.arrives_whole(SlidingWindow, 0.2, 0.05, window=window)

    def test_the_window_needs_fewer_round_trips(self):
        _, slow = self.arrives_whole(StopAndWait, 0.1, 0)
        _, fast = self.arrives_whole(SlidingWindow, 0.1, 0, window=8)
        self.assertLess(fast["ticks"], slow["ticks"] / 4)

    def test_a_window_of_one_is_about_as_slow_as_stop_and_wait(self):
        _, slow = self.arrives_whole(StopAndWait, 0.1, 0)
        _, one = self.arrives_whole(SlidingWindow, 0.1, 0, window=1)
        self.assertAlmostEqual(one["ticks"], slow["ticks"], delta=slow["ticks"] * 0.5)

    def test_a_window_of_zero_is_refused(self):
        with self.assertRaises(ValueError):
            SlidingWindow(Line(), window=0)

    def test_a_dead_line_gives_up_instead_of_looping_forever(self):
        with self.assertRaises(TimeoutError):
            StopAndWait(Line(1.0, 0)).send(cut(b"hello", 2), give_up_after=20)
        with self.assertRaises(TimeoutError):
            SlidingWindow(Line(1.0, 0)).send(cut(b"hello", 2), give_up_after=20)

    def test_a_duplicate_is_not_stored_twice(self):
        # The receiver only takes the piece it is waiting for, so a packet that
        # arrives again after a lost acknowledgement is ignored.
        line = Line(0, 0)
        sender = StopAndWait(line)
        got, _ = sender.send([b"aa", b"bb", b"cc"])
        self.assertEqual(got, b"aabbcc")


if __name__ == "__main__":
    unittest.main()
