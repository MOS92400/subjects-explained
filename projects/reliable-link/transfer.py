"""Sends the same file over the same bad line with both methods."""
from link import *

TEXT = (b"A reliable link is built on an unreliable one. The line loses packets, "
        b"damages them and delivers them late. The protocol notices and sends them "
        b"again, and the program above it sees a clean stream of bytes.") * 3


def run(method, loss, damage, **kwargs):
    line = Line(loss, damage, seed=7)
    pieces = cut(TEXT, 16)
    data, stats = method(line, **kwargs).send(pieces)
    return data, line, stats


def main():
    pieces = cut(TEXT, 16)
    print(f"{len(TEXT)} bytes in {len(pieces)} packets\n")
    print(f"{'Line':<22}{'Method':<16}{'Ticks':>8}{'Resends':>9}{'Lost':>7}{'Damaged':>9}")
    for name, loss, damage in (("perfect", 0.0, 0.0),
                               ("10% lost", 0.10, 0.0),
                               ("10% lost, 5% damaged", 0.10, 0.05),
                               ("30% lost", 0.30, 0.0)):
        for method_name, method, kwargs in (("stop and wait", StopAndWait, {}),
                                            ("window of 8", SlidingWindow, {"window": 8})):
            data, line, stats = run(method, loss, damage, **kwargs)
            assert data == TEXT, "the file arrived wrong"
            print(f"{name:<22}{method_name:<16}{stats['ticks']:>8}{stats['resends']:>9}"
                  f"{line.lost:>7}{line.broken:>9}")

    print("\nEvery transfer above arrived byte for byte correct, which is the point:")
    print("the line is unreliable and the file is not.")

    print("\nWhat the checksum catches")
    packet = Packet(3, b"hello world")
    print(f"  a sound packet: {packet.is_sound()}")
    print(f"  after one bit flips: {packet.damaged().is_sound()}")
    print("  It is weak by design. It catches ordinary damage and costs nothing,")
    print("  which is why a file transfer adds a stronger check of its own on top.")

    print("\nWhy the window is faster")
    print("  Stop and wait pays one round trip for every packet. A window of eight")
    print("  pays one for every eight, so on a slow line it finishes about eight")
    print("  times sooner. The table shows that in the ticks column.")


if __name__ == "__main__":
    main()
