import random

from level import LEVEL_SIZE, LEVEL_WIDTH, SPRITE_SIZE, heights_under
from prop import Prop
from sprites import props

SEED = 42  # the same scenery every time
TREE_PERCENT = 10  # chance of a tree on each column
BUSH_PERCENT = 20  # chance of a bush on each column without a tree
BUSH_WIDTHS = (16, 32)
TRUNK_WIDTH = 16  # the middle of a tree that has to stand on flat ground
BRANCH_CLEARANCE = SPRITE_SIZE  # how much higher the ground under branches can be


def calc_anchor(art) -> tuple[int, int]:
    return (art.FRAME_WIDTH // 2, art.FRAME_HEIGHT)


class Foliage(Prop):
    def __init__(self, art, x, y=None, scale=1):
        super().__init__(art, x, y, scale=scale, anchor=calc_anchor(art))


class Tree(Foliage):
    """A tree standing with the middle of its trunk at (x, y)."""

    def __init__(self, x, y=None, scale=1):
        super().__init__(props.tree, x, y, scale=scale)


class InvalidBushSize(Exception):
    """There is no bush sprite of the width asked for."""

    def __init__(self, width: int) -> None:
        self.width = width
        super().__init__(f"no bush sprite is {width} pixels wide")


class Bush(Prop):
    def __init__(self, width, x, y=None, scale=1):
        art = Bush.art(width)
        super().__init__(art, x, y, scale=scale, anchor=calc_anchor(art))

    @staticmethod
    def art(width):
        if width == 8:
            return props.bush_8x16
        if width == 16:
            return props.bush_16x16
        if width == 32:
            return props.bush_32x16
        raise InvalidBushSize(width)


class Scenery:
    """Trees and bushes along the level, sharing one Prop per sprite.

    Each plant is just a position; drawing moves the shared Prop there first.
    """

    def __init__(self):
        self.tree = Tree(0, 0)
        self.bushes = {width: Bush(width, 0, 0) for width in BUSH_WIDTHS}
        self.plants = scatter(self.tree, self.bushes)

    def draw(self, camera_x):
        for prop, x, y in self.plants:
            prop.x = x
            prop.y = y
            prop.draw(camera_x)


def scatter(tree: Tree, bushes: dict) -> list[tuple[Prop, int, int]]:
    """Where each plant goes, with its left edge on a column edge."""
    random.seed(SEED)
    plants = []
    right_edge = 0
    first_left = 0
    for column in range(LEVEL_SIZE - 1):  # the last column repeats the first
        left = column * SPRITE_SIZE
        roll = random.randrange(100)
        if roll < TREE_PERCENT:
            prop = tree
            width = prop.width()
            trunk = heights_under(left + (width - TRUNK_WIDTH) // 2, TRUNK_WIDTH)
            if len(trunk) > 1:
                continue
            ground = trunk.pop()
            # Smaller heights are higher up the screen
            if min(heights_under(left, width)) < ground - BRANCH_CLEARANCE:
                continue
        elif roll < TREE_PERCENT + BUSH_PERCENT:
            prop = bushes[BUSH_WIDTHS[random.randrange(len(BUSH_WIDTHS))]]
            width = prop.width()
            under = heights_under(left, width)
            if len(under) > 1:
                continue
            ground = under.pop()
        else:
            continue
        if left < right_edge:
            continue  # it would overlap the last one
        if not plants:
            first_left = left
        plants.append((prop, left + width // 2, ground))
        right_edge = left + width

    # The level loops, so the last plant mustn't reach round into the first
    while len(plants) > 1 and right_edge > LEVEL_WIDTH + first_left:
        plants.pop()
        prop, x, _ = plants[-1]
        right_edge = x + prop.width() // 2
    return plants
