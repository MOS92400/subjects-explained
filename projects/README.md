# Projects

Seven full projects, each the kind of work a course asks for at the end of a term. Each one
runs on its own with nothing but Python, and each has its own tests.

| Folder | Subject | What it does |
| --- | --- | --- |
| [drug-screen](drug-screen/) | Medicinal chemistry | Reads a molecule from its SMILES text and runs the filters a chemist runs: mass, logP, Lipinski, ligand efficiency. |
| [reliable-link](reliable-link/) | Computer networks | A file sent over a line that loses and damages packets: checksums, stop and wait, and a sliding window. |
| [index-engine](index-engine/) | Databases | A B-tree index and a planner that decides when using it would be slower than reading everything. |
| [rasterizer](rasterizer/) | Computer graphics | A 3D renderer: matrices, projection, back-face culling, a depth buffer, shading, and a PNG written by hand. |
| [word-index](word-index/) | Data structures | A search index over a pile of text, built on a dynamic array, a hash table, a trie, a heap and a deque, all written by hand. |
| [requirements-kit](requirements-kit/) | Software requirements | A requirements document written as data, with a checker that finds vague words, untested requirements and broken links, and builds the traceability matrix. |
| [parallel-lab](parallel-lab/) | Parallel and distributed computing | Threads against processes, Amdahl's law measured, a race condition made visible, and map-reduce. |

Each folder has its own README. To run one:

```
cd projects/<folder>
python3 -m unittest -v
```

Six more live in their own repositories: [project economics](https://github.com/MOS92400/project-economics),
[business simulation](https://github.com/MOS92400/business-simulation),
[test lab](https://github.com/MOS92400/test-lab),
[library design](https://github.com/MOS92400/library-design),
[capital budgeting](https://github.com/MOS92400/capital-budgeting),
[a shop database](https://github.com/MOS92400/business-database), [a flood study](https://github.com/MOS92400/flood-study)
and [machine learning from scratch](https://github.com/MOS92400/ml-from-scratch).
