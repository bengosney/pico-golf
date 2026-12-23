from actor import Actor
from level import ground_at
from sprites.equipment import ball_golf

EDGE_ROLL = 0.1
MAX_ROLL = 1
MIN_BOUNCE = 1.5


class Ball(Actor):
    def __init__(self, x, y=None):
        art = ball_golf
        y = y or -art.FRAME_HEIGHT
        super().__init__(art, x, y)
        self.vx = 0.75
        self.bounce = 0.5
        self.friction = 0.01

    def update(self):
        was_on_ground = self.is_on_ground()
        landing_speed = self.vy

        super().update()

        if self.is_on_ground() and not was_on_ground:
            if landing_speed > MIN_BOUNCE:
                self.vy = -landing_speed * self.bounce
            self.vx *= (1 + self.bounce) / 2

        if self.is_on_ground() and abs(self.vx) < MAX_ROLL:
            width = self.art.FRAME_WIDTH
            feet = self.y + self.art.FRAME_HEIGHT
            if ground_at(self.x + width / 2, 1) > feet:
                left = ground_at(self.x, 1)
                right = ground_at(self.x + width - 1, 1)
                self.vx += EDGE_ROLL if right > left else -EDGE_ROLL

        self.animation_speed = self.vx * 4
