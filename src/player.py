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

CLUB_NAMES = ["Driver", "Wood 3", "Wood 4", "Wood 5", "Iron 5", "Iron 6", "Iron 7"]
CLUB_STATS = [DRIVER, WOOD_3, WOOD_4, WOOD_5, IRON_5, IRON_6, IRON_7]
CLUBS = {name: stats for name, stats in zip(CLUB_NAMES, CLUB_STATS)}

MAX_POWER = 15
POWER_PER_FRAME = 0.25  # full power after 60 frames of holding the swing
TURN_DELAY = 4  # frames to hold a turn from standing before walking
WALK_RAMP = 6  # frames from starting to walk to full speed


class Player(Actor):
    """An actor that walks and jumps, picking its animation from what it's doing."""

    def __init__(self, art, x, action="idle", foot_inset=0):
        self.action = action
        self.foot_inset = foot_inset  # for frames wider than the character's feet
        self.foot_width = art.FRAME_WIDTH - 2 * foot_inset
        self.club = DRIVER
        self.power = 0.0  # builds up while the swing button is held
        self._facing = 1  # 1 for right, -1 for left
        self.last_turned = 0  # frames since facing last changed
        self.held = 0  # frames left or right has been held
        self.walked = 0  # frames since starting to walk
        super().__init__(art, x)  # places the player using ground_under

    @property
    def facing(self):
        return self._facing

    @facing.setter
    def facing(self, direction):
        if direction == self._facing:
            return
        self._facing = direction
        self.last_turned = 0
        if direction < 0:
            self.blit_flags |= HFLIP
        else:
            self.blit_flags &= ~HFLIP

    def ground_under(self, x):
        return ground_at(x + self.foot_inset, self.foot_width)

    def current_frames(self):
        return self.art.ACTIONS[self.action]

    def jump(self, velocity):
        if self.last_on_ground < 5 and self.vy >= 0:
            self.vy = velocity

    def move(self, distance):
        was_standing = self.action == "idle"
        self.last_turned += 1
        if distance:
            self.held += 1
            self.facing = 1 if distance > 0 else -1
        elif self.held:
            self.held = 0

        walking = distance and (not was_standing or self.last_turned >= TURN_DELAY)
        if walking:
            self.walked += 1
            self.step(distance * min(1, self.walked / WALK_RAMP))
        else:
            self.walked = 0

        if self.is_on_ground():
            self.action = "walk" if walking else "idle"

        if self.vy < 0:
            self.action = "jump"

    def charge(self):
        self.power = min(MAX_POWER, self.power + POWER_PER_FRAME)

    def hit_ball(self, balls: list[Ball]):
        power = int(self.power)
        self.power = 0.0
        width = self.width() + balls[0].width()
        for ball in balls:
            distance = self.distance_to(ball)
            if distance < width:
                ball += (power * self.club[0], -(power * self.club[1]))
