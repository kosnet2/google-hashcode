"""Google Hash Code 2019 (qualification round, "Photo slideshow") solution.

Post-contest solution (2026). It is not the code submitted during the 2019
round.

Pipeline:
  1. every horizontal photo becomes a slide on its own;
  2. vertical photos are paired greedily, preferring partners with few shared
     tags (a bigger combined tag set gives more room for good transitions);
  3. slides are chained greedily: from the current slide, look at up to
     `window` unused slides that share at least one tag with it (found through
     an inverted tag index, rarest tags first) and move to the one with the
     best transition score.

Usage:
    python main.py                        # solve the five default datasets in cwd
    python main.py -o out data/*.txt      # write the .out files into ./out
    python main.py -w 500 c_memorable_moments.txt
"""
import argparse
import os
import sys

DEFAULT_INPUTS = [
    'a_example.txt',
    'b_lovely_landscapes.txt',
    'c_memorable_moments.txt',
    'd_pet_pictures.txt',
    'e_shiny_selfies.txt',
]
DEFAULT_WINDOW = 200


def read_photos(path):
    """Return a list of (orientation, frozenset_of_tag_ids), indexed by photo id.

    Tag strings are mapped to small integers so set operations hash ints.
    """
    tag_ids = {}
    photos = []
    with open(path) as f:
        n = int(f.readline())
        for _ in range(n):
            parts = f.readline().split()
            orientation, count, tags = parts[0], int(parts[1]), parts[2:]
            if orientation not in ('H', 'V') or len(tags) != count:
                raise ValueError('{}: malformed photo line {!r}'.format(path, ' '.join(parts)))
            photos.append((orientation, frozenset(tag_ids.setdefault(t, len(tag_ids)) for t in tags)))
    return photos


def transition(a, b):
    """Interest of showing tag set b right after tag set a."""
    common = len(a & b)
    return min(common, len(a) - common, len(b) - common)


def pair_verticals(photos, window):
    """Greedy pairing of vertical photos.

    Verticals are sorted by tag count (largest first). Each unpaired photo is
    paired with the candidate, among the next `window` unpaired ones, that
    shares the fewest tags with it (ties: the larger union). O(V log V + V*W*t)
    for V verticals, window W and t tags per photo. An odd photo out is dropped.
    """
    verticals = sorted((i for i, (o, _) in enumerate(photos) if o == 'V'),
                       key=lambda i: (-len(photos[i][1]), i))
    used = [False] * len(verticals)
    slides = []
    for pos, pid in enumerate(verticals):
        if used[pos]:
            continue
        used[pos] = True
        tags = photos[pid][1]
        best_pos, best_key = None, None
        seen = 0
        nxt = pos + 1
        while nxt < len(verticals) and seen < window:
            if not used[nxt]:
                seen += 1
                other = photos[verticals[nxt]][1]
                shared = len(tags & other)
                key = (shared, -len(other))
                if best_key is None or key < best_key:
                    best_pos, best_key = nxt, key
                    if shared == 0 and len(other) == len(tags):
                        break  # cannot do better than disjoint and equally large
            nxt += 1
        if best_pos is None:
            break  # odd one out
        used[best_pos] = True
        partner = verticals[best_pos]
        slides.append(((pid, partner), tags | photos[partner][1]))
    return slides


def build_slides(photos, window):
    """All slides as ((photo ids...), frozenset of tags)."""
    slides = [((i,), tags) for i, (o, tags) in enumerate(photos) if o == 'H']
    slides.extend(pair_verticals(photos, window))
    return slides


def order_slides(slides, window):
    """Greedy nearest-neighbour chaining with a bounded candidate window.

    An inverted index maps each tag to the set of unused slides carrying it.
    From the current slide we walk its tags from rarest to most common and
    collect up to `window` unused candidates, then take the best transition
    (stopping early if the score reaches the upper bound |tags| // 2). If no
    unused slide shares a tag, we jump to the next unused slide in the initial
    order (sorted by tag count, largest first).

    Cost per step is O(t + W * t) set work for t tags per slide, so the whole
    chain is O(S * W * t) for S slides, instead of O(S^2 * t) for an
    exhaustive nearest-neighbour search.
    """
    n = len(slides)
    if n == 0:
        return []
    index = {}
    for s, (_, tags) in enumerate(slides):
        for t in tags:
            index.setdefault(t, set()).add(s)
    removed = dict.fromkeys(index, 0)

    def take(s):
        used[s] = True
        for t in slides[s][1]:
            bucket = index[t]
            bucket.discard(s)
            removed[t] += 1
            # Python sets do not shrink on deletion; rebuild so iterating the
            # first few members stays cheap.
            if removed[t] > 64 and removed[t] > len(bucket):
                index[t] = set(bucket)
                removed[t] = 0

    fallback = sorted(range(n), key=lambda s: (-len(slides[s][1]), s))
    fb_pos = 0
    used = [False] * n
    order = [fallback[0]]
    take(fallback[0])

    for _ in range(n - 1):
        cur_tags = slides[order[-1]][1]
        bound = len(cur_tags) // 2
        best, best_score = None, -1
        seen = 0
        for t in sorted(cur_tags, key=lambda t: len(index[t])):
            for s in index[t]:
                if seen >= window:
                    break
                seen += 1
                score = transition(cur_tags, slides[s][1])
                if score > best_score:
                    best, best_score = s, score
                    if score >= bound:
                        break
            if seen >= window or best_score >= bound:
                break
        if best is None:
            while used[fallback[fb_pos]]:
                fb_pos += 1
            best = fallback[fb_pos]
        order.append(best)
        take(best)
    return order


def solve(photos, window=DEFAULT_WINDOW):
    """Return the slideshow as a list of tuples of photo ids."""
    slides = build_slides(photos, window)
    return [slides[s][0] for s in order_slides(slides, window)]


def write_output(path, slideshow):
    with open(path, 'w') as f:
        f.write('{}\n'.format(len(slideshow)))
        for slide in slideshow:
            f.write(' '.join(map(str, slide)) + '\n')


def output_path(infile, out_dir=None):
    """a_example.txt -> a_example.out (next to the input, or in out_dir)."""
    base = os.path.splitext(os.path.basename(infile))[0] + '.out'
    return os.path.join(out_dir if out_dir else os.path.dirname(infile), base)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Hash Code 2019 Photo slideshow solver')
    parser.add_argument('inputs', nargs='*', default=DEFAULT_INPUTS,
                        help='input files (default: the five round datasets in cwd)')
    parser.add_argument('-o', '--out-dir', default=None,
                        help='directory for .out files (default: next to each input)')
    parser.add_argument('-w', '--window', type=int, default=DEFAULT_WINDOW,
                        help='candidates examined per step (default: %(default)s); '
                             'larger is slower and usually scores higher')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='print the slide count and estimated score')
    args = parser.parse_args(argv)
    if args.window < 1:
        parser.error('--window must be at least 1')

    if args.out_dir:
        os.makedirs(args.out_dir, exist_ok=True)
    for infile in args.inputs:
        photos = read_photos(infile)
        slideshow = solve(photos, args.window)
        outfile = output_path(infile, args.out_dir)
        write_output(outfile, slideshow)
        if args.verbose:
            tags = [frozenset().union(*(photos[p][1] for p in s)) for s in slideshow]
            score = sum(transition(a, b) for a, b in zip(tags, tags[1:]))
            print('{} -> {} ({} slides, score {:,})'.format(infile, outfile, len(slideshow), score))
        else:
            print('{} -> {}'.format(infile, outfile))


if __name__ == '__main__':
    sys.exit(main())
