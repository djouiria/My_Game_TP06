from monster_profile import MonsterProfile, register

from abilities.fire_attack import FireAttack
from tough_damage import ToughDamage


@register
class FireMonster(MonsterProfile):

    """Level 2: shoots fireballs and takes several hits to kill."""

    level = 2
    health = 8              # 8 hits (was 5), so the bar goes down in 8 steps
    speed = 5
    chase_speed = 6.5
    dodge_chance = 0.4
    ammo = 22
    infinite_ammo = True

    image = "images/monster_lev2.png"
    scale = 0.25

    def make_ability(self, screen):
        return FireAttack(self, screen)

    def make_damage_strategy(self):
        return ToughDamage()
