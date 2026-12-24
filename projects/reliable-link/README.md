# Reliable link

The internet is built on lines that lose packets, damage them and deliver them late. This
project builds a reliable transfer on top of a deliberately bad one, so you can watch every
packet.

```
python3 transfer.py        # the same file over four kinds of bad line
python3 -m unittest -v     # the tests
```

## What is in it

- **A checksum**, the real internet one: add the bytes in pairs, fold the carries, flip
  the result. It is weak on purpose, because it has to cost almost nothing.
- **A line** that loses and damages packets at whatever rate you set, with a seed so a run
  can be repeated exactly.
- **Stop and wait**: send one packet, wait for the acknowledgement, send the next. Simple,
  correct, and slow, because the line sits idle for a whole round trip each time.
- **A sliding window**: send several before waiting. On a slow line a window of eight
  finishes about eight times sooner, which the ticks column shows.

## What the report shows

The same file crosses a perfect line, a line losing one packet in ten, a line that also
damages one in twenty, and a line losing nearly a third. Every transfer arrives byte for
byte correct. That is the whole point: the line is unreliable and the file is not.

## Tests

Twenty-four tests. Among them: losses come out at about the rate asked for, the same seed
gives the same line twice, a transfer over a line losing 40% still delivers the exact
bytes, the window needs at least four times fewer round trips, a window of one behaves
like stop and wait, a completely dead line gives up instead of looping forever, and a
packet that arrives twice is not stored twice.

One test documents a weakness rather than a feature: the checksum adds pairs of bytes, and
addition does not care about order, so two swapped pairs slip through. Knowing where a
check fails matters as much as knowing that it works.

## Limits

No real sockets, no congestion control, no connection setup, and acknowledgements that
cannot arrive out of order. TCP adds all of that on top of exactly these ideas.

MIT license.
