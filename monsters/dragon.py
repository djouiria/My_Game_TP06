import theme
from monster_profile import MonsterProfile
from monster_entrance import MonsterEntrance

from abilities.fire_attack import FireAttack
from tough_damage import ToughDamage


class Dragon(MonsterProfile):
    """Fire-breathing monster, resistant to bullets."""

    level = 0
    health = 5
    speed = 5
    chase_speed = 6.5
    dodge_chance = 0.5

    image = theme.resource("images", "monsters", "dragon.png")
    scale = 0.3

    def make_entrance(self, screen_rect):
        return MonsterEntrance(self, screen_rect)

    def make_ability(self, screen):
        return FireAttack(self, screen)

    def make_damage_strategy(self):
        return ToughDamage()