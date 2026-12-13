"""Independent scorer for Hash Code 2020 "Book Scanning" submissions.

Replays a submission against its input file using the round's rules:

* libraries sign up one at a time, in the order they appear in the submission;
* a library can start scanning the day after its sign-up finishes and scans at
  most `scans_per_day` books per day, in the order listed, until day D;
* every distinct scanned book adds its score once (duplicates count once,
  books scanned after the deadline count zero).

The submission is also validated (library ids exist, each library appears at
most once, listed books belong to the library, counts match).

Usage:
    python scorer.py a_example.txt a_example.out
    python scorer.py --all [DIR]   # score every <name>.txt / <name>.out pair in DIR
"""
import argparse
import glob
import os
import sys


class SubmissionError(ValueError):
    pass


def read_ints(path):
    with open(path) as f:
        return [[int(x) for x in line.split()] for line in f if line.strip()]


def parse_input(path):
    lines = read_ints(path)
    num_books, num_libs, days = lines[0]
    scores = lines[1]
    if len(scores) != num_books:
        raise ValueError('{}: expected {} book scores, got {}'.format(path, num_books, len(scores)))
    libraries = []
    for i in range(num_libs):
        n, signup, per_day = lines[2 + 2 * i]
        books = lines[3 + 2 * i] if n else []
        libraries.append((signup, per_day, set(books)))
    return scores, libraries, days


def parse_output(path):
    lines = read_ints(path)
    if not lines:
        raise SubmissionError('empty submission')
    count = lines[0][0]
    plan, pos = [], 1
    for _ in range(count):
        if pos >= len(lines):
            raise SubmissionError('submission declares {} libraries but is truncated'.format(count))
        lib_id, k = lines[pos]
        books = lines[pos + 1] if pos + 1 < len(lines) else []
        if len(books) != k:
            raise SubmissionError('library {}: declares {} books, lists {}'.format(lib_id, k, len(books)))
        plan.append((lib_id, books))
        pos += 2
    return plan


def score(input_path, output_path):
    scores, libraries, days = parse_input(input_path)
    plan = parse_output(output_path)

    seen_libs = set()
    scanned = set()
    day = 0
    for lib_id, books in plan:
        if not 0 <= lib_id < len(libraries):
            raise SubmissionError('unknown library id {}'.format(lib_id))
        if lib_id in seen_libs:
            raise SubmissionError('library {} signed up twice'.format(lib_id))
        seen_libs.add(lib_id)
        signup, per_day, owned = libraries[lib_id]
        foreign = [b for b in books if b not in owned]
        if foreign:
            raise SubmissionError('library {} does not own book {}'.format(lib_id, foreign[0]))
        if len(set(books)) != len(books):
            raise SubmissionError('library {} lists a book twice'.format(lib_id))
        day += signup
        if day >= days:
            continue  # signed up too late to scan anything
        capacity = (days - day) * per_day
        scanned.update(books[:capacity])
    return sum(scores[b] for b in scanned)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Score a Hash Code 2020 Book Scanning submission')
    parser.add_argument('paths', nargs='*', help='INPUT OUTPUT, or a directory with --all')
    parser.add_argument('--all', action='store_true',
                        help='score every <name>.txt that has a matching <name>.out')
    args = parser.parse_args(argv)

    if args.all:
        directory = args.paths[0] if args.paths else '.'
        total = 0
        for txt in sorted(glob.glob(os.path.join(directory, '*.txt'))):
            out = os.path.splitext(txt)[0] + '.out'
            if not os.path.exists(out):
                continue
            s = score(txt, out)
            total += s
            print('{:<32} {:>12,}'.format(os.path.basename(txt), s))
        print('{:<32} {:>12,}'.format('TOTAL', total))
    elif len(args.paths) == 2:
        print(score(*args.paths))
    else:
        parser.error('give INPUT OUTPUT, or --all [DIR]')


if __name__ == '__main__':
    sys.exit(main())
