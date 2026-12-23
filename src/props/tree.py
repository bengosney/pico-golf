from prop import Prop
from sprites.props import tree

SCALE = 4


class Tree(Prop):
    """A tree standing with the middle of its trunk at (x, y)."""

    def __init__(self, x, y=None):
        anchor = (tree.FRAME_WIDTH // 2, tree.FRAME_HEIGHT)
        super().__init__(tree, x, y, scale=SCALE, anchor=anchor)
