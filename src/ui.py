from level import SCREEN_SIZE
from player import CLUBS, MAX_POWER, Player

ALIGN_LEFT = 0
ALIGN_TOP = 0
ALIGN_RIGHT = 1
ALIGN_BOTTOM = 2

MARGIN = 2

CLUB_NAMES = {stats: name for name, stats in CLUBS.items()}


def place(at_end: int, size: int) -> int:
    """Position along one axis: against the far edge if at_end, else the near one."""
    if at_end:
        return SCREEN_SIZE - MARGIN - size
    return MARGIN


class UI:
    def __init__(self) -> None:
        self.stacked = [0, 0, 0, 0]  # height of text already drawn in each corner

    def draw(self, player: Player):
        self.stacked = [0, 0, 0, 0]
        self.text(CLUB_NAMES[player.club], ALIGN_RIGHT)
        power = int(player.power / MAX_POWER * 100)
        self.text(f"Power: {power}%", ALIGN_RIGHT)

    def text(self, message: str, alignment: int = ALIGN_TOP | ALIGN_LEFT) -> None:
        """Draw text in the screen corner named by alignment, top-left by default.

        Text in the same corner stacks: down from the top, up from the bottom.
        """
        width, height = measure(message)
        x = place(alignment & ALIGN_RIGHT, width)
        y = place(alignment & ALIGN_BOTTOM, height)
        if alignment & ALIGN_BOTTOM:
            y -= self.stacked[alignment]
        else:
            y += self.stacked[alignment]
        self.stacked[alignment] += height
        text(message, x, y)
