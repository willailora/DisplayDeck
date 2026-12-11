"""Remove the key-colour fringe that chroma keying leaves on a transparent animation.

The motion workflow keys a flat green or blue background out of every frame. Hair strands,
clothing edges and small gaps keep a tint of that colour. Rule, for the key channel K and the
larger of the two other channels M:

* pixels within `edge` px of transparency (or semi-transparent): if K > M, set K = M;
* any other pixel: only if K exceeds M by more than `threshold` (a visible tint, such as a
  pocket of background between hair strands). Natural colours stay untouched.

Alpha is never changed, so the silhouette and the pack checks are unaffected.
Command line: python despill.py <in.webp> <out.webp> [--key green|blue|red]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence

CHANNEL = {'red': 0, 'green': 1, 'blue': 2}


def _grow(mask, steps):
    grown = mask.copy()
    for _ in range(steps):
        padded = np.pad(grown, 1)
        grown = (padded[1:-1, 1:-1] | padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
                 | padded[:-2, :-2] | padded[:-2, 2:] | padded[2:, :-2] | padded[2:, 2:])
    return grown


def despill_frame(image, key='green', edge=3, threshold=8):
    """Return (cleaned RGBA image, number of changed pixels)."""
    channel = CHANNEL[key]
    others = [i for i in range(3) if i != channel]
    pixels = np.asarray(image.convert('RGBA')).copy()
    rgb = pixels[..., :3].astype(np.int16)
    ceiling = rgb[..., others].max(axis=2)
    excess = rgb[..., channel] - ceiling
    alpha = pixels[..., 3]
    near = _grow(alpha == 0, edge) | (alpha < 255)
    spill = (alpha > 0) & ((excess > threshold) | (near & (excess > 0)))
    pixels[..., channel] = np.where(spill, ceiling, rgb[..., channel]).astype(np.uint8)
    return Image.fromarray(pixels, 'RGBA'), int(spill.sum())


def despill_animation(source, target, key='green', edge=3, threshold=8):
    """Write a lossless animated WebP with the same frames and durations. Returns changed pixels."""
    frames, durations, changed = [], [], 0
    with Image.open(source) as animation:
        for frame in ImageSequence.Iterator(animation):
            rgba = frame.convert('RGBA')  # decode first: Pillow fills frame.info['duration'] only afterwards
            durations.append(int(frame.info.get('duration', 100)))
            clean, count = despill_frame(rgba, key, edge, threshold)
            frames.append(clean)
            changed += count
    frames[0].save(target, save_all=True, append_images=frames[1:], duration=durations, loop=0,
                   lossless=True, exact=True, method=4)
    with Image.open(target) as check:
        if check.n_frames != len(frames):
            raise ValueError('Despilled animation changed its frame count')
    return changed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--key', choices=sorted(CHANNEL), default='green')
    parser.add_argument('--edge', type=int, default=3, help='Edge width in pixels (default 3)')
    parser.add_argument('--threshold', type=int, default=8, help='Interior tint threshold (default 8)')
    args = parser.parse_args()
    print(despill_animation(args.source, args.target, args.key, args.edge, args.threshold), 'pixels changed')
