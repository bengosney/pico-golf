import math

from level import LEVEL_WIDTH, SPRITE_SIZE, ground_at
from prop import Prop

GRAVITY = 1
MAX_STEP_UP = SPRITE_SIZE // 2


class Actor(Prop):
    """A Prop that moves: call update() each tick for velocity, gravity and collision."""

    def __init__(self, art, x, y=None, action="idle"):
        super().__init__(art, x, y, action)
        if not y:
            # Placed again, as a subclass may stand on less than the full frame
            self.y = float(self.ground_under(x) - art.FRAME_HEIGHT)
        self.last_idle = 0  # updates since the action was last idle
        self.last_on_ground = 0
        self.bounce = 1
        self.friction = 0
        self.vx = 0
        self.vy = 0

    def distance_to(self, other: "Actor") -> float:
        """Distance between centres, the short way round the looping level."""
        x, y = self.centre()
        other_x, other_y = other.centre()
        dx = (other_x - x) % LEVEL_WIDTH
        if dx > LEVEL_WIDTH / 2:
            dx -= LEVEL_WIDTH
        return math.sqrt(dx * dx + (other_y - y) ** 2)

    def ground_under(self, x):
        return ground_at(x, self.art.FRAME_WIDTH)

    def __add__(self, velocity: tuple[float, float]) -> "Actor":
        """Push the actor: actor += (vx, vy) adds to its velocity."""
        vx, vy = velocity
        self.vx += vx
        self.vy += vy
        return self

    def is_on_ground(self) -> bool:
        return self.last_on_ground == 0

    def step(self, distance) -> bool:
        """Move sideways unless the ground ahead is too high to step up onto."""
        new_x = self.x + distance
        feet = self.y + self.art.FRAME_HEIGHT
        if feet - self.ground_under(new_x) > MAX_STEP_UP:
            return False
        self.x = new_x
        return True

    def update(self):
        self.last_idle = 0 if self.action == "idle" else self.last_idle + 1
        if not self.step(self.vx):
            self.vx = -self.vx * self.bounce

        if self.is_on_ground() and self.vx:
            slow = min(self.friction, abs(self.vx))
            self.vx -= slow if self.vx > 0 else -slow

        if abs(self.vx) < 0.1:
            self.vx = 0

        ground = self.ground_under(self.x)
        feet = min(self.y + self.art.FRAME_HEIGHT + self.vy, ground)
        self.vy += GRAVITY

        if feet == ground:
            self.vy = 0
            self.last_on_ground = 0
        else:
            self.last_on_ground += 1

        self.y = feet - self.art.FRAME_HEIGHT
