# Hash Code 2020 – Book Scanning (qualification round)

> **Original contest submission** (2020, team CodeFrequency). The algorithm is
> as submitted during the round; only a command-line entry point, a scorer and
> tests were added later.

Team **CodeFrequency**'s solution to the online qualification round of
[Google Hash Code](https://en.wikipedia.org/wiki/Hash_Code_(programming_competition)) 2020.
A greedy scheduling heuristic in plain Python (standard library only), written
during the 4-hour round, plus an independent scorer and tests added afterwards.

**Final round score: 26,372,973** (per-dataset breakdown [below](#results)).

## The problem in short

You get a set of books, each with a score, and a set of libraries. Each library
owns some of the books, needs a number of days to *sign up*, and once signed up
can ship a fixed number of books per day. Only one library can be signing up at
any time, and everything must finish within a global deadline of `D` days.

The output is an ordered list of libraries to sign up and, for each, the order
in which its books are shipped. The score is the sum of the scores of all
*distinct* books scanned before the deadline: scanning the same book twice
earns nothing extra.

It is a combinatorial optimisation problem with a set-cover and scheduling
flavour, too large to solve exactly at the sizes of the round's bigger
datasets. Hash Code scores the absolute
result per dataset, so the practical answer is a fast heuristic tuned to the
shape of each input.

## Approach

`main.py` is a single-pass greedy simulation:

1. **Parse** each library and sort its books by score, highest first.
2. **Rank libraries** with a metric chosen per dataset (the datasets have very
   different shapes, so one metric did not fit all). With `T` = sign-up days,
   `R` = books per day, `N` = books in the library, `D` = deadline:

   | Dataset | Metric | Order | Intuition |
   |---|---|---|---|
   | a (example) | `(T/D) * (sample book score * R)` | ascending | ad hoc, only for the tiny example |
   | b, d | `(T/D) * (R/N)` | ascending | short sign-up first, weighted by how long a library takes to drain |
   | c | `T/D` | ascending | sign-up time dominates: shortest first |
   | e | `N * R / T` | descending | scan throughput per sign-up day |
   | f | `N / T` | descending | catalogue size per sign-up day |

3. **Simulate** the timeline: libraries sign up one after another in ranked
   order. While library *k* signs up, every already-active library scans
   `R * T_k` books, always taking its best remaining book that no other
   library has claimed yet and that has a non-zero score. A library that runs
   out of useful books leaves the active set.
4. **Write** the libraries in sign-up order with the books each one claimed,
   skipping libraries that ended up with no books.

Claiming a book globally the moment one library scans it keeps scan capacity
from being spent on duplicates, which earn nothing.

**Complexity.** With `L` libraries and `M` (library, book) pairs in the input:
`O(M log M)` to sort the libraries' books, `O(L log L)` to rank libraries, and
the simulation visits each (library, book) pair once through a per-library
cursor, plus one step per simulated scan slot. Memory is `O(M)`.

**Known simplifications** (kept as written in the round, since changing them
would change the submitted results): the simulation advances in chunks equal
to the next library's sign-up time, so its running score is an estimate and a
library may list more books than it can ship before the deadline. That does not
invalidate a submission, as books past the deadline simply score zero.
`scorer.py` applies the exact rules.

## Results

Scores from the official Hash Code judge for the submitted outputs
(screenshot in [`score.png`](score.png)):

| Dataset | Score |
|---|---:|
| A – example | 21 |
| B – read on | 5,822,900 |
| C – incunabula | 5,467,966 |
| D – tough choices | 4,815,525 |
| E – so many books | 4,948,901 |
| F – libraries of the world | 5,317,660 |
| **Total** | **26,372,973** |

The round's input files belong to Google and are not included in this
repository; they are in Google's
[coding-competitions-archive](https://github.com/google/coding-competitions-archive/tree/main/hashcode/hashcode_2020_qualification_round).
To reproduce the table, put them in this folder and run the commands below;
`scorer.py --all` prints the per-dataset breakdown.

## Usage

Requires Python 3.10+ and nothing else.

Run from this folder (`2020-book-scanning/`):

```bash
# solve the six round datasets in the current directory
# (a_example.txt ... f_libraries_of_the_world.txt -> *.out next to them)
python main.py

# solve specific files, write the submissions to ./out
python main.py -o out path/to/b_read_on.txt path/to/e_so_many_books.txt

# the ordering metric comes from the first letter of the file name;
# override it for other inputs
python main.py --metric e my_instance.txt

# score one submission, or every <name>.txt / <name>.out pair in a directory
python scorer.py b_read_on.txt b_read_on.out
python scorer.py --all .
```

`scorer.py` replays a submission against its input with the round's rules
(sequential sign-up, per-day scan capacity, deadline, distinct books) and
rejects invalid submissions: unknown or repeated libraries, books a library
does not own, and wrong book counts.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use a small hand-made instance (`tests/data/a_tiny.txt`) with
expected scores worked out by hand. They check the scorer on hand-computed
plans (deadline cut-off, scan capacity, duplicate books, invalid submissions)
and that the solver produces a valid submission for every metric. GitHub
Actions runs them on Python 3.10, 3.12 and 3.13.

## Project structure

```
2020-book-scanning/
├── main.py                 # solver: parsing, library ranking, greedy simulation, CLI
├── scorer.py               # independent validator and scorer for submissions
├── tests/
│   ├── data/a_tiny.txt     # small hand-made instance
│   └── test_solution.py    # unit tests for scorer and solver
└── score.png               # judge's score breakdown for the submitted outputs
```

## License

[MIT](../LICENSE). The Hash Code problem and its datasets are Google's and are
not covered by this license.
