"""Independent scorer for Hash Code 2019 "Photo slideshow" submissions.

Rules applied:

* a slide is either one horizontal photo or two different vertical photos;
* every photo is used at most once, and the slideshow has at least one slide;
* the score is the sum, over each pair of consecutive slides A -> B, of
  min(|A & B|, |A - B|, |B - A|) on the slides' tag sets (a vertical slide's
  tags are the union of its two photos' tags).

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


def parse_input(path):
    """List of (orientation, frozenset of tag strings), indexed by photo id."""
    with open(path) as f:
        n = int(f.readline())
        photos = []
        for _ in range(n):
            parts = f.readline().split()
            if len(parts) < 2 or len(parts) - 2 != int(parts[1]):
                raise ValueError('{}: malformed photo line {!r}'.format(path, ' '.join(parts)))
            photos.append((parts[0], frozenset(parts[2:])))
    return photos


def parse_output(path):
    with open(path) as f:
        lines = [line.split() for line in f if line.strip()]
    if not lines:
        raise SubmissionError('empty submission')
    try:
        count = int(lines[0][0])
        slides = [tuple(int(x) for x in line) for line in lines[1:]]
    except ValueError as e:
        raise SubmissionError('non-integer value: {}'.format(e))
    if len(lines[0]) != 1:
        raise SubmissionError('first line must hold only the slide count')
    if count != len(slides):
        raise SubmissionError('declares {} slides, lists {}'.format(count, len(slides)))
    if count < 1:
        raise SubmissionError('a slideshow needs at least one slide')
    return slides


def slide_tags(photos, slides):
    used = set()
    result = []
    for n, slide in enumerate(slides, 1):
        for p in slide:
            if not 0 <= p < len(photos):
                raise SubmissionError('slide {}: unknown photo id {}'.format(n, p))
            if p in used:
                raise SubmissionError('slide {}: photo {} used more than once'.format(n, p))
            used.add(p)
        kinds = [photos[p][0] for p in slide]
        if kinds == ['H']:
            pass
        elif kinds == ['V', 'V']:
            pass
        else:
            raise SubmissionError('slide {}: needs one H photo or two V photos, got {}'.format(
                n, ' '.join('{}({})'.format(p, k) for p, k in zip(slide, kinds))))
        result.append(frozenset().union(*(photos[p][1] for p in slide)))
    return result


def score(input_path, output_path):
    tags = slide_tags(parse_input(input_path), parse_output(output_path))
    total = 0
    for a, b in zip(tags, tags[1:]):
        common = len(a & b)
        total += min(common, len(a) - common, len(b) - common)
    return total


def main(argv=None):
    parser = argparse.ArgumentParser(description='Score a Hash Code 2019 Photo slideshow submission')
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
