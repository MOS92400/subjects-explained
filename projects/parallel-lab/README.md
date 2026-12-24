# Parallel lab

Four machines do not make a job four times faster. This project measures why, on whatever
machine you run it on.

```
python3 measure.py         # the measurements
python3 -m unittest -v     # the tests
```

## What it measures

**Threads against processes.** The same arithmetic is run on one core, on threads, and on
separate processes. Threads barely help, because Python runs one thread of bytecode at a
time. Processes do help, because each has its own interpreter.

**The opposite case.** Eight jobs that only wait, the way a network call waits. Here
threads are almost eight times faster, because a waiting thread holds nothing up. Same
language, same tool, opposite result: the question is never "are threads good" but "is
this job waiting or working".

**Amdahl's law.** A table of the best speed-up possible when part of the job cannot be
split. A quarter left serial caps everything at four times faster, on any hardware ever
built. The measured speed-up is printed next to it, so you can see which row the real
program is on.

**A race condition.** Four threads add to one counter with no lock. Adding one is three
steps, read, add, write, and a thread interrupted between them loses an addition. The plain
run often comes out right, which is exactly what makes the bug dangerous. The report then
runs it again with the thread handing over on purpose between reading and writing, and
thousands of additions disappear every time.

**Map and reduce.** Counting words across several texts, each in its own process, then
adding the results. Nothing is shared while the work runs, so no lock is needed anywhere.
That is the real lesson: the fix for a race is usually not a better lock, it is not sharing.

## Tests

Seventeen tests. They check that all three ways of running the work give the same answer,
that splitting work into pieces loses nothing, that Amdahl's law behaves (work that splits
perfectly scales perfectly, work that cannot be split never speeds up, efficiency falls as
workers are added), that the locked counter is always right, that the unlocked one can
never be too high, and that widening the window always loses additions.

## Limits

One machine, no network, and standard CPython with its global lock. On a free-threaded
build the thread numbers change and the race gets worse. The measurements come from the
machine you run them on, so they will not match the ones above.

MIT license.
