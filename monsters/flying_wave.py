"""Level 3: waves of flying monsters. Kill 30 to win.

The picture is chosen in theme.py (FLYING_ENEMY).
This is the hardest level: more monsters, faster, and they shoot arrows.
"""

import theme
from monster_profile import MonsterProfile, register


@register
class FlyingWave(MonsterProfile):

    level = 3
    wave_mode = True            # tells the game to use waves, not one monster

    kills_to_win = 30           # the win condition (was 20)
    points_per_kill = 60        # score for every flying monster killed
    start_count = 3             # monsters on the screen at the start (was 2)
    max_count = 8               # never more than this at the same time (was 6)
    kills_per_extra = 4         # one more monster every 4 kills
    base_speed = 2.6            # starting speed (was 2.0)
    speed_gain = 0.10           # speed added with every kill

    # The arrows shot by the flying monsters (medium speed).
    fire_size = 22              # size of the arrow's hit box
    fire_speed = 6              # arrow speed (medium)
    arrow_interval_min = 1400   # each monster shoots every 1.4 to 2.8 seconds
    arrow_interval_max = 2800
    max_arrows = 8              # never more than this on the screen

    ammo = 20
    infinite_ammo = True        # the hero needs many bullets in this level

    # The single Monster object still exists but is not used in this level.
    image = theme.FLYING_ENEMY["image"]