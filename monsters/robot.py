import theme
from monster_profile import MonsterProfile
from monster_entrance import MonsterEntrance

from projectile_attack import ProjectileAttack
from tough_damage import ToughDamage


class Robot(MonsterProfile):
    """Fast, fragile monster that dodges a lot and shoots quickly."""

    level = 0
    health = 2
    speed = 3
    chase_speed = 5
    dodge_chance = 0.4
    fire_size = 16
    fire_speed = 3
    fire_interval = 900

    image = theme.resource("images", "monsters", "robot.png")
    scale = 0.09

    def make_entrance(self, screen_rect):
        return MonsterEntrance(self, screen_rect)

    def make_ability(self, screen):
        # blue shots: (outer color, inner color)
        return ProjectileAttack(self, screen, style="ball",
                                colors=((30, 120, 255), (170, 220, 255)))

    def make_damage_strategy(self):
        return ToughDamage()