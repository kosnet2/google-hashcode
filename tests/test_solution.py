"""Tests for the solver and the scorer on a small hand-checked instance.

tests/data/a_tiny.txt (7 books, 3 libraries, 8 days):

    scores   0:4 1:7 2:1 3:9 4:0 5:3 6:5
    lib 0    signup 3, 1 book/day, books {0, 3, 5, 6}
    lib 1    signup 1, 2 books/day, books {1, 3, 4}
    lib 2    signup 4, 1 book/day,  books {2, 6, 0}
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import main  # noqa: E402
import scorer  # noqa: E402

TINY = os.path.join(ROOT, 'tests', 'data', 'a_tiny.txt')


def solve(*argv):
    with contextlib.redirect_stdout(io.StringIO()):
        main.main(list(argv))


def write(directory, name, text):
    path = os.path.join(directory, name)
    with open(path, 'w') as f:
        f.write(text)
    return path


class ScorerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def score(self, submission):
        return scorer.score(TINY, write(self.tmp.name, 'sub.out', submission))

    def test_hand_computed_plan(self):
        # lib 1 signs up on day 0 and scans days 1..7 (books 3, 1 -> 16);
        # lib 2 signs up days 1..4 and scans days 5..7 (books 6, 0, 2 -> 10);
        # lib 0 finishes signing up on day 8 = D and scans nothing.
        self.assertEqual(self.score('3\n1 2\n3 1\n2 3\n6 0 2\n0 1\n5\n'), 26)

    def test_scan_capacity_is_enforced(self):
        # lib 0 signs up days 0..2 and has 5 days x 1 book: only the first 4 listed count.
        self.assertEqual(self.score('1\n0 4\n3 6 0 5\n'), 9 + 5 + 4 + 3)
        # lib 2 signs up days 0..3, then 4 scan days, but owns only 3 books.
        self.assertEqual(self.score('1\n2 3\n2 6 0\n'), 1 + 5 + 4)

    def test_duplicate_books_count_once(self):
        self.assertEqual(self.score('2\n1 1\n3\n0 1\n3\n'), 9)

    def test_invalid_submissions_are_rejected(self):
        for bad in ('1\n1 1\n0\n',          # library 1 does not own book 0
                    '2\n1 1\n3\n1 1\n1\n',  # library signed up twice
                    '1\n9 1\n0\n',          # unknown library
                    '1\n1 2\n3\n'):         # count mismatch
            with self.assertRaises(scorer.SubmissionError):
                self.score(bad)


class SolverTest(unittest.TestCase):
    def test_solver_output_is_valid_and_scores_26(self):
        with tempfile.TemporaryDirectory() as tmp:
            solve('-o', tmp, TINY)
            out = os.path.join(tmp, 'a_tiny.out')
            self.assertEqual(scorer.score(TINY, out), 26)

    def test_every_metric_produces_a_valid_submission(self):
        for metric in 'abcdef':
            with self.subTest(metric=metric), tempfile.TemporaryDirectory() as tmp:
                solve('-m', metric, '-o', tmp, TINY)
                self.assertGreater(scorer.score(TINY, os.path.join(tmp, 'a_tiny.out')), 0)

    def test_unknown_dataset_name_needs_explicit_metric(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(TINY) as f:
                path = write(tmp, 'zz.txt', f.read())
            with self.assertRaises(ValueError):
                solve('-o', tmp, path)


if __name__ == '__main__':
    unittest.main()
