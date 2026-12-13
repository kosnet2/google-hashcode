# Hash Code 2019 – Photo slideshow (qualification round)

> **Post-contest solution (2026).** Written after the round. It is not the
> code submitted during the 2019 contest.

A greedy two-phase heuristic in plain Python (standard library only), with an
independent scorer and unit tests.

## The problem in short

You get a collection of photos. Each is either horizontal or vertical and
carries a set of tags. A slideshow is a sequence of slides, where a slide
shows one horizontal photo or two vertical photos side by side (its tags are
the union of both). Each photo can be used at most once, and not every photo
has to be used.

Every pair of consecutive slides A → B earns

```
min(|A ∩ B|, |A \ B|, |B \ A|)
```

so a good transition shares about half its tags: too much overlap or too
little both score low. The goal is to maximise the sum over the whole
slideshow. Ordering the slides is a maximum-weight Hamiltonian path in a
dense graph, and the largest datasets have up to about 90,000 photos, so
exact methods are out and the work is in fast heuristics.

## Approach

1. **Slides.** Each horizontal photo is a slide. Vertical photos are sorted by
   tag count (largest first) and each is paired with the candidate, among the
   next `W` unpaired verticals, that shares the fewest tags with it (ties: the
   larger combined set). Little overlap makes the combined slide bigger, which
   raises the ceiling on every transition it takes part in (a slide with `t`
   tags can earn at most `⌊t/2⌋` per transition).
2. **Ordering.** Greedy nearest neighbour with a bounded candidate set:
   - Tags are mapped to integers and stored as `frozenset`s. An inverted
     index maps each tag to the set of still-unused slides that carry it.
   - From the current slide, walk its tags from rarest to most common and
     collect up to `W` unused candidates that share at least one tag (a
     candidate sharing no tag would score 0 anyway). Move to the best one,
     stopping early once a candidate reaches the `⌊t/2⌋` upper bound.
   - If no unused slide shares a tag, jump to the next unused slide in a
     fallback order (largest tag sets first).
   - Using a slide removes it from its tags' index sets. Python sets do not
     shrink on deletion, so a set is rebuilt once its deletions outnumber
     its remaining entries; iterating it then stays cheap.

**Complexity.** With `S` slides, `t` tags per slide and window `W`:
pairing is `O(V log V + V·W·t)` for `V` vertical photos, ordering is
`O(S·W·t)` plus `O(S·t)` index maintenance. An exhaustive nearest-neighbour
search would be `O(S²·t)`, which is about 6.4·10⁹ set operations for 80,000
slides.

**Trade-offs.**
- `W` trades time for score. On a synthetic instance shaped like the
  largest dataset (80,000 vertical photos, ~18 tags from a 500-tag
  vocabulary) a single run took about 4 s with `W=50`, 9 s with the default
  `W=200` and 41 s with `W=1000`, and the score rose by about 25% from
  `W=50` to `W=1000`.
- Walking the rarest tags first spends the window on candidates that share
  specific tags rather than on members of one huge common-tag bucket.
- The greedy chain never revisits a decision. Local search on the finished
  order (2-opt, or swapping vertical partners between slides) would add
  score at extra run time; it is not implemented.
- The solver is deterministic: same input and window, same output.

## Results

Scores on the five official round datasets, computed with `scorer.py`
(this solution was not submitted to the 2019 judge, so these are not
official judge scores). Times are for a single run of all five files in
CPython on a laptop.

| Dataset | Photos | `W=200` (default) | `W=1000` |
|---|---:|---:|---:|
| a_example | 4 | 2 | 2 |
| b_lovely_landscapes | 80,000 | 201,978 | 201,978 |
| c_memorable_moments | 1,000 | 1,479 | 1,479 |
| d_pet_pictures | 90,000 | 396,500 | 430,337 |
| e_shiny_selfies | 80,000 | 326,471 | 368,147 |
| **Total** | | **926,430** | **1,001,943** |
| Run time | | ~50 s | ~2 min |

A wider window only changes the result on `d` and `e` (+8.5% and +12.8%);
on `a`, `b` and `c` the greedy already finds the same chain at `W=200`.

To reproduce, put the five input files from Google's archive (see below)
in this folder and run:

```bash
python main.py -v -w 1000   # writes a_example.out ... e_shiny_selfies.out
python scorer.py --all .    # per-dataset and total score
```

Datasets: Google's [coding-competitions-archive](https://github.com/google/coding-competitions-archive/tree/main/hashcode/hashcode_2019_qualification_round)
(`a_example.txt`, `b_lovely_landscapes.txt`, `c_memorable_moments.txt`,
`d_pet_pictures.txt`, `e_shiny_selfies.txt`).

## Usage

Requires Python 3.10+ and nothing else. Run from this folder
(`2019-photo-slideshow/`):

```bash
# solve the five round datasets in the current directory
python main.py

# specific files, outputs in ./out, print slide count and score
python main.py -v -o out path/to/d_pet_pictures.txt

# bigger candidate window: slower, usually better
python main.py -w 1000 e_shiny_selfies.txt

# score a submission
python scorer.py d_pet_pictures.txt d_pet_pictures.out
```

`scorer.py` rejects invalid submissions: a photo used twice, a vertical photo
alone, a slide with two horizontal photos or a mixed pair, unknown photo ids,
a wrong slide count, or an empty slideshow.

## Tests

```bash
python -m unittest discover -s tests -v
```

`tests/data/tiny.txt` is a hand-built 6-photo instance. The tests check the
scorer against two hand-computed slideshows (scores 3 and 5; 5 is the optimum
for this instance, confirmed by brute force), check that each rule violation
is rejected, and check that the solver's output is valid on the tiny instance
and on a random 300-photo instance.

## Files

```
2019-photo-slideshow/
├── main.py                # solver: parsing, vertical pairing, greedy ordering, CLI
├── scorer.py              # independent validator and scorer
└── tests/
    ├── data/tiny.txt      # hand-built instance
    └── test_slideshow.py
```

## License

[MIT](../LICENSE). The Hash Code problem and its datasets are Google's and are
not covered by this license.
