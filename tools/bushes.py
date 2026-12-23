# /// script
# dependencies = ["pillow"]
# ///
"""Generate a bush sprite in the style of raw_assets/props/bush.pxo.

The bush is a row of overlapping round clumps on the bottom of the canvas,
lit from the top left and speckled like the hand drawn one. The same size and
seed always give the same bush, so rebuilding doesn't change it.
"""

import argparse
import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

LIGHT = (-0.53, -0.85)  # direction the light comes from, top left

# Darkest last, with the share of pixels each colour gets in the hand drawn bush
PALETTE = [
    ((75, 105, 47), 0.40),
    ((44, 79, 27), 0.40),
    ((19, 53, 12), 0.18),
    ((3, 27, 3), 0.02),
]


@dataclass
class Clump:
    x: float
    y: float
    radius: float


def make_clumps(rng: random.Random, width: int, height: int) -> list[Clump]:
    """Spread clumps along the canvas, sitting on or just below the bottom edge."""
    count = max(1, round(width / (height * 0.7)))
    spacing = width / count
    clumps = []
    for i in range(count):
        smallest = min(spacing * 0.7, height * 0.375)
        largest = min(spacing * 1.0, height * 0.53)
        radius = rng.uniform(smallest, largest)
        x = (i + 0.5) * spacing + rng.uniform(-0.15, 0.15) * spacing
        x = min(max(x, radius - 1), width - radius + 1)
        y = height - radius + rng.uniform(0.5, 2.0)
        clumps.append(Clump(x, y, radius))
    rng.shuffle(clumps)  # later clumps are in front
    return clumps


def front_clump(clumps: list[Clump], px: float, py: float, wobble: float):
    """The frontmost clump covering a pixel centre, with the edge roughened."""
    for clump in reversed(clumps):
        if math.dist((px, py), (clump.x, clump.y)) < clump.radius + wobble:
            return clump
    return None


def brightness(clump: Clump, clumps: list[Clump], px: float, py: float) -> float:
    """Higher towards each clump's lit top left, lower at its edge and in crevices."""
    dx, dy = (px - clump.x) / clump.radius, (py - clump.y) / clump.radius
    lit = dx * LIGHT[0] + dy * LIGHT[1]
    edge = dx * dx + dy * dy
    value = 0.45 * lit - 0.4 * edge
    behind = clumps[: clumps.index(clump)]
    if edge > 0.5 and any(
        math.dist((px, py), (other.x, other.y)) < other.radius for other in behind
    ):
        value -= 0.6  # shadow where this clump overlaps one behind it
    return value


def make_bush(rng: random.Random, width: int, height: int) -> Image.Image:
    clumps = make_clumps(rng, width, height)
    values = {}
    for py in range(height):
        for px in range(width):
            centre = (px + 0.5, py + 0.5)
            clump = front_clump(clumps, *centre, rng.uniform(-0.6, 0.4))
            if clump:
                speckle = rng.uniform(-0.7, 0.7)
                values[px, py] = brightness(clump, clumps, *centre) + speckle

    for _ in range(rng.randint(0, 2)):  # the odd gap along the bottom
        values.pop((rng.randrange(width), height - 1), None)

    image = Image.new("RGBA", (width, height))
    ranked = sorted(values, key=lambda pixel: values[pixel], reverse=True)
    start = 0.0
    for colour, share in PALETTE:
        end = start + share * len(ranked)
        for pixel in ranked[round(start) : round(end)]:
            image.putpixel(pixel, (*colour, 255))
        start = end
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)
    parser.add_argument("output", type=Path, help="the PNG to write")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    make_bush(rng, args.width, args.height).save(args.output)
    print(f"{args.width}x{args.height} bush written to {args.output}")


if __name__ == "__main__":
    main()
