from prop import Prop
from sprites.props import bush, tree


def calc_anchor(art) -> tuple[int, int]:
    return (art.FRAME_WIDTH // 2, art.FRAME_HEIGHT)


class Tree(Prop):
    """A tree standing with the middle of its trunk at (x, y)."""

    def __init__(self, x, y=None, scale=1):
        super().__init__(tree, x, y, scale=scale, anchor=calc_anchor(tree))


class Bush(Prop):
    def __init__(self, x, y=None, scale=1):
        super().__init__(bush, x, y, scale=scale, anchor=calc_anchor(bush))
