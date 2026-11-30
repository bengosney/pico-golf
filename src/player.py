from actor import Actor
from ball import Ball
from level import ground_at

DRIVER = (0.85, 0.40)
WOOD_3 = (0.67, 0.45)
WOOD_4 = (0.58, 0.48)
WOOD_5 = (0.50, 0.52)
IRON_5 = (0.40, 0.56)
IRON_6 = (0.33, 0.60)
IRON_7 = (0.27, 0.65)

CLUBS = [DRIVER, WOOD_3, WOOD_4, WOOD_5, IRON_5, IRON_6, IRON_7]


class Player(Actor):
    """An actor that walks and jumps, picking its animation from what it's doing."""

    def __init__(self, art, x, action="idle", foot_inset=0):
        self.action = action
        self.foot_inset = foot_inset  # for frames wider than the character's feet
        self.foot_width = art.FRAME_WIDTH - 2 * foot_inset
        self.club = DRIVER
        super().__init__(art, x)  # places the player using ground_under

    def ground_under(self, x):
        return ground_at(x + self.foot_inset, self.foot_width)

    def current_frames(self):
        return self.art.ACTIONS[self.action]

    def jump(self, velocity):
        if self.last_on_ground < 5 and self.vy >= 0:
            self.vy = velocity

    def move(self, distance):
        self.step(distance)

        if distance > 0:
            self.blit_flags |= HFLIP
        if distance < 0:
            self.blit_flags &= ~HFLIP

        if self.is_on_ground():
            if distance == 0:
                self.action = "idle"
            else:
                self.action = "walk"

        if self.vy < 0:
            self.action = "jump"

    def hit_ball(self, power: int, balls: list[Ball]):
        width = self.width() + balls[0].width()
        for ball in balls:
            distance = self.distance_to(ball)
            if distance < width:
                adjusted_power = min(15, power // 4)
                ball += (
                    adjusted_power * self.club[0],
                    -(adjusted_power * self.club[1]),
                )
