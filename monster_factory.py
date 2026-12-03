from abc import ABC, abstractmethod

from monster import Monster
from flying_enemy import FlyingEnemy
from hero import Hero
from monsters.zombie import Zombie
from monsters.dragon import Dragon
from monsters.robot import Robot


class MonsterCreator(ABC):
    """Creator: declares the factory method create_monster().

    Subclasses decide WHICH monster is created.
    """

    def __init__(self, settings, screen, hero=None):
        self.settings = settings
        self.screen = screen
        self.hero = hero

    @abstractmethod
    def create_monster(self):
        """The factory method."""

    def spawn(self, group=None):
        """Create a monster and (optionally) add it to a sprite group."""
        monster = self.create_monster()
        if group is not None:
            group.add(monster)
        return monster


class ZombieCreator(MonsterCreator):
    def create_monster(self):
        return Monster(self.settings, self.screen, profile=Zombie())


class DragonCreator(MonsterCreator):
    def create_monster(self):
        return Monster(self.settings, self.screen, profile=Dragon())


class RobotCreator(MonsterCreator):
    def create_monster(self):
        return Monster(self.settings, self.screen, profile=Robot())


class FlyingEnemyCreator(MonsterCreator):
    """Wraps the existing FlyingEnemy so it also comes from a factory."""

    def __init__(self, settings, screen, hero, speed=2.0):
        super().__init__(settings, screen, hero)
        self.speed = speed

    def create_monster(self):
        hero = self.hero or Hero.get_instance()
        return FlyingEnemy(self.screen.get_rect(), hero, self.speed)


CREATORS = {
    "zombie": ZombieCreator,
    "dragon": DragonCreator,
    "robot": RobotCreator,
    "flying": FlyingEnemyCreator,
}


def get_creator(kind, settings, screen, hero=None):
    """Return the creator for a monster type name, e.g. get_creator("dragon", ...)."""
    return CREATORS[kind](settings, screen, hero)