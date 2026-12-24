# Projects

Six full projects, each the kind of work a course asks for at the end of a term. Each one
runs on its own with nothing but Python, and each has its own tests.

| Folder | Subject | What it does |
| --- | --- | --- |
| [business-simulation](business-simulation/) | Models and business simulation | How many desks a bank branch should open, by simulating the day event by event, with its own random number generators and thirty replications. |
| [test-lab](test-lab/) | Software testing | A shipping price calculator and the tests that hold it down, plus a coverage tracer and a mutation tester, both written from scratch. |
| [word-index](word-index/) | Data structures | A search index over a pile of text, built on a dynamic array, a hash table, a trie, a heap and a deque, all written by hand. |
| [requirements-kit](requirements-kit/) | Software requirements | A requirements document written as data, with a checker that finds vague words, untested requirements and broken links, and builds the traceability matrix. |
| [parallel-lab](parallel-lab/) | Parallel and distributed computing | Threads against processes, Amdahl's law measured, a race condition made visible, and map-reduce. |
| [library-design](library-design/) | Object-oriented analysis and design | A library lending system, with the design decisions written out in DESIGN.md. |

Each folder has its own README. To run one:

```
cd projects/<folder>
python3 -m unittest -v
```

Five more projects live in their own repositories: [project economics](https://github.com/MOS92400/project-economics),
[capital budgeting](https://github.com/MOS92400/capital-budgeting),
[a shop database](https://github.com/MOS92400/business-database), [a flood study](https://github.com/MOS92400/flood-study)
and [machine learning from scratch](https://github.com/MOS92400/ml-from-scratch).
