"""Tests for the 2019 solver and scorer on a small hand-built instance.

tests/data/tiny.txt (6 photos):

    0 H  sun sea sand beach
    1 V  dog park
    2 V  cat sofa sun
    3 H  sea beach boat sky
    4 V  dog beach
    5 H  snow ski sky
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

TINY = os.path.join(ROOT, 'tests', 'data', 'tiny.txt')


def write(directory, name, text):
    path = os.path.join(directory, name)
    with open(path, 'w') as f:
        f.write(text)
    return path


def run_solver(*argv):
    with contextlib.redirect_stdout(io.StringIO()):
        main.main(list(argv))


class ScorerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def score(self, submission):
        return scorer.score(TINY, write(self.tmp.name, 'sub.out', submission))

    def test_hand_computed_slideshow(self):
        # 0 -> 3:        common {sea, beach}=2, only-0 {sun, sand}=2, only-3 {boat, sky}=2 -> 2
        # 3 -> (1, 4):   slide tags {dog, park, beach}; common {beach}=1          -> 1
        # (1, 4) -> 5:   nothing in common                                       -> 0
        self.assertEqual(self.score('4\n0\n3\n1 4\n5\n'), 3)

    def test_best_slideshow(self):
        # 5 -> 3:        common {sky}=1, only-5 2, only-3 3                       -> 1
        # 3 -> 0:        common {sea, beach}=2, 2, 2                             -> 2
        # 0 -> (2, 4):   slide tags {cat, sofa, sun, dog, beach};
        #                common {sun, beach}=2, only-0 {sea, sand}=2, only-B 3   -> 2
        # 5 is the optimum for this instance (checked by brute force).
        self.assertEqual(self.score('4\n5\n3\n0\n2 4\n'), 5)

    def test_single_slide_scores_zero(self):
        self.assertEqual(self.score('1\n0\n'), 0)

    def test_invalid_submissions_are_rejected(self):
        for bad in ('1\n1\n',          # vertical photo alone
                    '1\n0 3\n',        # two horizontal photos
                    '1\n0 1\n',        # horizontal + vertical
                    '1\n1 1\n',        # same vertical photo twice in a slide
                    '2\n0\n0\n',       # photo reused
                    '1\n6\n',          # unknown photo id
                    '2\n0\n',          # count mismatch
                    '0\n'):            # empty slideshow
            with self.subTest(submission=bad), self.assertRaises(scorer.SubmissionError):
                self.score(bad)


class SolverTest(unittest.TestCase):
    def test_transition(self):
        a, b = frozenset('abcd'), frozenset('cdef')
        self.assertEqual(main.transition(a, b), 2)
        self.assertEqual(main.transition(a, frozenset('xy')), 0)
        self.assertEqual(main.transition(a, a), 0)

    def test_verticals_paired_with_least_overlap(self):
        photos = [('V', frozenset('abc')), ('V', frozenset('ab')), ('V', frozenset('de')),
                  ('V', frozenset('ab'))]
        pairs = sorted(sorted(ids) for ids, _ in main.pair_verticals(photos, window=10))
        self.assertEqual(pairs, [[0, 2], [1, 3]])

    def test_solver_output_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_solver('-o', tmp, TINY)
            got = scorer.score(TINY, os.path.join(tmp, 'tiny.out'))
        # Deterministic greedy result; the optimum is 5 (see ScorerTest).
        self.assertEqual(got, 4)

    def test_window_of_one_still_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_solver('-w', '1', '-o', tmp, TINY)
            self.assertGreaterEqual(scorer.score(TINY, os.path.join(tmp, 'tiny.out')), 0)

    def test_every_photo_used_at_most_once_on_random_instance(self):
        import random
        rng = random.Random(2019)
        lines = ['300']
        for _ in range(300):
            tags = rng.sample(['t%d' % i for i in range(40)], rng.randint(1, 8))
            lines.append('{} {} {}'.format(rng.choice('HV'), len(tags), ' '.join(tags)))
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, 'r.txt', '\n'.join(lines) + '\n')
            run_solver('-w', '20', '-o', tmp, path)
            # scorer.score raises SubmissionError on any rule violation
            self.assertGreater(scorer.score(path, os.path.join(tmp, 'r.out')), 0)


if __name__ == '__main__':
    unittest.main()
