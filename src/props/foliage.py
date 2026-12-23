from prop import Prop
from sprites import props


def calc_anchor(art) -> tuple[int, int]:
    return (art.FRAME_WIDTH // 2, art.FRAME_HEIGHT)


class Tree(Prop):
    """A tree standing with the middle of its trunk at (x, y)."""

    def __init__(self, x, y=None, scale=1):
        super().__init__(props.tree, x, y, scale=scale, anchor=calc_anchor(props.tree))


class Bush(Prop):
    def __init__(self, x, y=None, scale=1):
        super().__init__(
            props.bush_32x16, x, y, scale=scale, anchor=calc_anchor(props.bush_32x16)
        )
