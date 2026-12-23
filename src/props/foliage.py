from prop import Prop
from sprites import props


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
