# Subjects explained

[![tests](https://github.com/MOS92400/subjects-explained/actions/workflows/tests.yml/badge.svg)](https://github.com/MOS92400/subjects-explained/actions/workflows/tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

What is linear algebra for? What do you learn in microbiology? This site answers in simple English, with one short page for each of 136 university subjects: the main ideas, an example, sometimes a small demo, and a quiz that corrects you as you answer.

Read it: https://mos92400.github.io/subjects-explained/

The site has two parts:

- **[Business and human sciences](https://mos92400.github.io/subjects-explained/#business)**, for business students: marketing, finance, management, law, logistics, psychology, ethics, writing.
- **[Code, science and engineering](https://mos92400.github.io/subjects-explained/#technical)**: programming, networks, data and AI, math, physics, engineering, biology, chemistry.

These pages are an introduction. They don't replace a course or a textbook.

## Labs

51 small projects you can play with. Change a number and see what happens. [Open the labs](https://mos92400.github.io/subjects-explained/tools/labs/).

- For business: does an advert pay, which page sells better, the price of a bond, the real cost of a loan, who pays a tax, where to put a warehouse, why queues explode, and more.
- For code, science and engineering: processor scheduling, text compression, passwords, a model with a score that lies, solar panels, a beam that bends, DNA to protein, and more.

The math is in `tools/labs/logic.js` and `logic2.js`, with tests. The models are simple on purpose: use them to learn, not to build a bridge or choose an investment.

## Bigger projects

Fifteen full projects, each with its own tests. Seven live in the [projects](projects/) folder:

- [Drug screen](projects/drug-screen/): reads molecules from SMILES text and runs the filters a medicinal chemist runs.
- [Reliable link](projects/reliable-link/): a file sent over a line that loses and damages packets.
- [Index engine](projects/index-engine/): a B-tree index and a query planner that knows when to ignore it.
- [Rasterizer](projects/rasterizer/): a 3D renderer written from nothing, down to writing the PNG by hand.
- [Word index](projects/word-index/): a search index built on a dynamic array, a hash table, a trie, a heap and a deque, all written by hand.
- [Requirements kit](projects/requirements-kit/): a requirements document a program can check, with its traceability matrix.
- [Parallel lab](projects/parallel-lab/): threads against processes, Amdahl's law, and a race condition made visible.

Five more have their own repositories:

- [Project economics](https://github.com/MOS92400/project-economics): comparing three ways to run a quarry over ten years.
- [Business simulation](https://github.com/MOS92400/business-simulation): how many desks a bank branch should open, simulated event by event.
- [Test lab](https://github.com/MOS92400/test-lab): designed tests, a coverage tracer and a mutation tester.
- [Library design](https://github.com/MOS92400/library-design): a lending system, with its design decisions written out.

- [Capital budgeting](https://github.com/MOS92400/capital-budgeting): should a company invest? NPV, IRR, payback and a sensitivity check.
- [Business database](https://github.com/MOS92400/business-database): a shop in SQL, with the constraints and the twelve queries an owner really runs.
- [Flood study](https://github.com/MOS92400/flood-study): rainfall statistics, runoff, the design flood, and what a dam would have to hold.
- [Machine learning from scratch](https://github.com/MOS92400/ml-from-scratch): four classifiers in plain Python, compared on two datasets.

## Tools

Some subjects have a small tool in the `tools` folder: a cash plan for a startup, a comparison of two countries on the Sustainable Development Goals, a contract checker for law exercises, and questions to find new ideas.

## Help us

A page is wrong, or your subject is missing? Read [CONTRIBUTING.md](CONTRIBUTING.md). You can fix a page from your browser in a few minutes, without knowing how to code.

The text is in `subjects.js` and `more-subjects.js`. `node --test` (Node.js 20 or later) checks that every subject is complete and that the numbers in many of the examples are right.

## Want to help

The quickest way in: pick a subject you have actually studied and read its page. If
something is wrong, or the example is weak, or a quiz answer is arguable, change it. You
can do it from the browser without installing anything, and [How to help](CONTRIBUTING.md)
walks through it in five lines.

Tasks that are open right now are in [the issues](https://github.com/MOS92400/subjects-explained/issues),
and the ones marked **good first issue** need no setup at all. Subjects missing a page,
subjects missing a small project, and pages written by someone who never took the course
are all fair game.

## Keywords

university subjects explained, what is this subject for, study guide in simple english,
business studies, marketing, finance, accounting, logistics, supply chain, management,
economics, programming, data structures, algorithms, databases, computer networks,
machine learning, artificial intelligence, mathematics, statistics, physics, chemistry,
biology, civil engineering, electrical engineering, free open educational resource

## License

MIT. See [LICENSE](LICENSE).
