from abc import ABC, abstractmethod

import theme
from level import Level, MonsterSpot
from monster_factory import CREATORS


class LevelBuilder(ABC):
    """Builder interface: the steps to build a level."""

    @abstractmethod
    def reset(self): ...

    @abstractmethod
    def set_name(self, name): ...

    @abstractmethod
    def set_background(self, path): ...

    @abstractmethod
    def add_monster(self, kind, x, y): ...

    @abstractmethod
    def set_weapon(self, ammo=None, infinite_ammo=None,
                   bullets_allowed=3, bullet_speed=7): ...

    @abstractmethod
    def set_rewards(self, win_reward=1000, ammo_bonus=50, hit_points=10): ...

    @abstractmethod
    def build(self): ...


class StandardLevelBuilder(LevelBuilder):
    """ConcreteBuilder: builds a Level step by step."""

    def __init__(self):
        self.reset()

    def reset(self):
        self._level = Level()
        return self

    def set_name(self, name):
        self._level.name = name
        return self

    def set_background(self, path):
        self._level.background = path
        return self

    def add_monster(self, kind, x, y):
        if kind not in CREATORS or kind == "flying":
            raise ValueError("Unknown monster kind: %r" % kind)
        if not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError("Position must be between 0 and 1: (%s, %s)" % (x, y))
        self._level.monsters.append(MonsterSpot(kind, x, y))
        return self

    def set_weapon(self, ammo=None, infinite_ammo=None,
                   bullets_allowed=3, bullet_speed=7):
        lvl = self._level
        lvl.ammo = ammo
        lvl.infinite_ammo = infinite_ammo
        lvl.bullets_allowed = bullets_allowed
        lvl.bullet_speed = bullet_speed
        return self

    def set_rewards(self, win_reward=1000, ammo_bonus=50, hit_points=10):
        lvl = self._level
        lvl.win_reward = win_reward
        lvl.ammo_bonus = ammo_bonus
        lvl.hit_points = hit_points
        return self

    def build(self):
        """Return the finished level and start a fresh one."""
        level = self._level
        self.reset()
        return level


class LevelDirector:
    """Director: knows the recipe (the order of the steps) of each level."""

    ALT_BACKGROUND = theme.resource("images", "backgrounds", "space2.jpg")

    def __init__(self, builder):
        self.builder = builder

    def build_easy(self):
        """Level 1: just the main monster."""
        return (self.builder.reset()
                .set_name("Easy")
                .set_background(None)
                .set_weapon()
                .set_rewards(win_reward=1000, ammo_bonus=50, hit_points=10)
                .build())

    def build_boss(self):
        """Level 2: the boss with two escorts, unlimited ammo, bigger reward."""
        return (self.builder.reset()
                .set_name("Boss")
                .set_background(self.ALT_BACKGROUND)
                .add_monster("zombie", 0.2, 0.30)
                .add_monster("robot", 0.8, 0.30)
                .set_weapon(infinite_ammo=True, bullets_allowed=4, bullet_speed=8)
                .set_rewards(win_reward=1500, ammo_bonus=0, hit_points=15)
                .build())

    def build_waves(self):
        """Level 3: waves of flying monsters (no extra monsters)."""
        return (self.builder.reset()
                .set_name("Waves")
                .set_background(None)
                .set_weapon(bullets_allowed=3, bullet_speed=7)
                .set_rewards(win_reward=2000, ammo_bonus=0, hit_points=10)
                .build())

    def build_for(self, level_number):
        """level_number is `level = N` of the monster profile."""
        recipes = {1: self.build_easy, 2: self.build_boss, 3: self.build_waves}
        return recipes.get(level_number, self.build_easy)()