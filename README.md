# Google Hash Code – qualification round solutions

[![CI](https://github.com/kosnet2/google-hashcode/actions/workflows/ci.yml/badge.svg)](https://github.com/kosnet2/google-hashcode/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Solutions to two qualification rounds of
[Google Hash Code](https://en.wikipedia.org/wiki/Hash_Code_(programming_competition)),
the team optimisation contest that Google ran until 2022. Each round is one
NP-hard optimisation problem with several large datasets, scored on the
absolute quality of the output, so both solutions are fast greedy heuristics
in plain Python (standard library only), each with an independent scorer and
unit tests.

| Year | Problem | Folder | Status | Approach | Score |
|---|---|---|---|---|---|
| 2020 | Book Scanning: sign up libraries and ship books before a deadline | [`2020-book-scanning/`](2020-book-scanning/) | **Original contest submission** (2020, team CodeFrequency) | per-dataset library ranking + greedy scan simulation | 26,372,973 (official judge) |
| 2019 | Photo slideshow: order photos so consecutive slides are "interesting" | [`2019-photo-slideshow/`](2019-photo-slideshow/) | **Post-contest solution** | vertical pairing by least overlap + greedy chaining via an inverted tag index | 1,001,943¹ |

¹ Scored with the official scoring rules on Google's official round datasets.

Each folder has its own README with the problem in short, the approach,
complexity, how to run it and results.

## Quick start

Requires Python 3.10+.

```bash
cd 2020-book-scanning && python -m unittest discover -s tests && cd ..
cd 2019-photo-slideshow && python -m unittest discover -s tests && cd ..
```

The round datasets are Google's and are not included. They are published in
Google's [coding-competitions-archive](https://github.com/google/coding-competitions-archive/tree/main/hashcode)
(`hashcode_2019_qualification_round/`, `hashcode_2020_qualification_round/`).
Copy them into the matching folder and run `python main.py` there, then
`python scorer.py --all .` for the per-dataset scores.

## Layout

```
.
├── 2020-book-scanning/       # main.py (solver), scorer.py, tests/, score.png
├── 2019-photo-slideshow/     # main.py (solver), scorer.py, tests/
├── .github/workflows/ci.yml  # runs both years' tests on Python 3.10, 3.12, 3.13
└── LICENSE
```

## License

[MIT](LICENSE). The Hash Code problems and datasets are Google's and are not
covered by this license.
