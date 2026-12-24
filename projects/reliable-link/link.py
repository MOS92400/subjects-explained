"""Sending a file over a line that loses, delays and corrupts what you send.

The internet is built on exactly this problem. Nothing here imports a network
library: the unreliable line is simulated, so every packet can be watched.
"""
import random


def checksum(data):
    """The internet checksum: add the bytes in pairs, fold the carries, flip it.

    It is weak on purpose. It catches the usual damage and costs almost nothing.
    """
    if len(data) % 2:
        data = data + b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) + data[i + 1]
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


class Packet:
    __slots__ = ("number", "payload", "is_ack", "sum")

    def __init__(self, number, payload=b"", is_ack=False, sum_=None):
        self.number = number
        self.payload = payload
        self.is_ack = is_ack
        self.sum = checksum(self.body()) if sum_ is None else sum_

    def body(self):
        return self.number.to_bytes(4, "big") + (b"\x01" if self.is_ack else b"\x00") \
            + self.payload

    def is_sound(self):
        return self.sum == checksum(self.body())

    def damaged(self):
        """A copy with one bit flipped, the way a bad cable damages a packet."""
        if not self.payload:
            return Packet(self.number ^ 1, self.payload, self.is_ack, self.sum)
        payload = bytearray(self.payload)
        payload[0] ^= 0x01
        return Packet(self.number, bytes(payload), self.is_ack, self.sum)

    def __repr__(self):
        kind = "ack" if self.is_ack else "data"
        return f"{kind} {self.number}"


class Line:
    """The line between the two machines. It loses, damages and reorders packets."""

    def __init__(self, loss=0.0, damage=0.0, seed=1):
        if not 0 <= loss <= 1 or not 0 <= damage <= 1:
            raise ValueError("Loss and damage are shares between 0 and 1.")
        self.loss, self.damage = loss, damage
        self.rng = random.Random(seed)
        self.sent = self.lost = self.broken = 0

    def carry(self, packet):
        """Returns the packet as it arrives, or None if it never does."""
        self.sent += 1
        if self.rng.random() < self.loss:
            self.lost += 1
            return None
        if self.rng.random() < self.damage:
            self.broken += 1
            return packet.damaged()
        return packet


class StopAndWait:
    """Send one packet, wait for its acknowledgement, send the next.

    Simple and correct, and slow: the line sits idle for a whole round trip
    after every packet.
    """

    def __init__(self, line, trip=1):
        self.line = line
        self.trip = trip          # How many ticks a round trip takes.

    def send(self, pieces, give_up_after=200):
        received, ticks, resends = [], 0, 0
        for number, piece in enumerate(pieces):
            tries = 0
            while True:
                if tries > give_up_after:
                    raise TimeoutError(f"Piece {number} never got through.")
                ticks += self.trip
                arrived = self.line.carry(Packet(number, piece))
                reply = None
                if arrived is not None and arrived.is_sound():
                    # The receiver only accepts the piece it is waiting for.
                    if arrived.number == len(received):
                        received.append(arrived.payload)
                    reply = self.line.carry(Packet(arrived.number, is_ack=True))
                if reply is not None and reply.is_sound() and reply.number == number:
                    break
                tries += 1
                resends += 1
        return b"".join(received), {"ticks": ticks, "resends": resends}


class SlidingWindow:
    """Send several packets before waiting, and resend only what is missing.

    This is what makes a real link fast: while one packet is crossing, the next
    ones are already on their way.
    """

    def __init__(self, line, window=4, trip=1):
        if window < 1:
            raise ValueError("The window holds at least one packet.")
        self.line, self.window, self.trip = line, window, trip

    def send(self, pieces, give_up_after=400):
        total = len(pieces)
        received = {}
        confirmed = [False] * total
        base, ticks, resends, rounds = 0, 0, 0, 0

        while base < total:
            rounds += 1
            if rounds > give_up_after:
                raise TimeoutError("The transfer never finished.")
            in_flight = [n for n in range(base, min(base + self.window, total))
                         if not confirmed[n]]
            # Everything in the window travels together, so one round trip
            # covers the whole window instead of one packet.
            ticks += self.trip
            for number in in_flight:
                if confirmed[number]:
                    continue
                arrived = self.line.carry(Packet(number, pieces[number]))
                if arrived is None or not arrived.is_sound():
                    resends += 1
                    continue
                received[arrived.number] = arrived.payload
                reply = self.line.carry(Packet(arrived.number, is_ack=True))
                if reply is not None and reply.is_sound():
                    confirmed[reply.number] = True
                else:
                    resends += 1
            while base < total and confirmed[base]:
                base += 1
        return b"".join(received[n] for n in range(total)), \
            {"ticks": ticks, "resends": resends}


def cut(data, size=8):
    if size < 1:
        raise ValueError("A piece holds at least one byte.")
    return [data[i:i + size] for i in range(0, len(data), size)]
