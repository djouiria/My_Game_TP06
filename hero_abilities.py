import math
from abc import ABC, abstractmethod

import pygame

# One minute. Put 10_000 here while testing (10 seconds).
ABILITY_DURATION = 60_000


class HeroAbility(ABC):
    """Component: what the hero's abilities can do."""

    @abstractmethod
    def take_damage(self):
        """Lose one life. Returns False if nothing was lost."""

    @abstractmethod
    def speed(self):
        """Movement speed of the hero."""

    @abstractmethod
    def describe(self, now):
        """List of (name, seconds left) of the active abilities."""

    @abstractmethod
    def refresh(self, ability_class, until, now):
        """If this ability is already active, extend it. Returns True if done."""


class BaseAbility(HeroAbility):
    """Concrete component: the normal hero (no special ability)."""

    def __init__(self, hero):
        self.hero = hero

    def take_damage(self):
        return self.hero.basic_take_damage()

    def speed(self):
        return self.hero.settings.hero_speed_factor

    def describe(self, now):
        return []

    def refresh(self, ability_class, until, now):
        return False


class AbilityDecorator(HeroAbility):
    """Decorator: wraps another ability and changes part of its behavior
    for a limited time. Everything else is passed to the wrapped ability."""

    NAME = ""

    def __init__(self, inner, until):
        self.inner = inner
        self.until = until          # time (ms) when this ability ends

    def _active(self, now=None):
        if now is None:
            now = pygame.time.get_ticks()
        return now < self.until

    def take_damage(self):
        return self.inner.take_damage()

    def speed(self):
        return self.inner.speed()

    def describe(self, now):
        items = self.inner.describe(now)
        if self._active(now):
            items = items + [(self.NAME, math.ceil((self.until - now) / 1000))]
        return items

    def refresh(self, ability_class, until, now):
        if type(self) is ability_class and self._active(now):
            self.until = until
            return True
        return self.inner.refresh(ability_class, until, now)


class Invincible(AbilityDecorator):
    """The hero cannot lose lives."""

    NAME = "Invincible"

    def take_damage(self):
        if self._active():
            return False
        return self.inner.take_damage()


class SpeedBoost(AbilityDecorator):
    """The hero moves faster."""

    NAME = "Speed boost"
    FACTOR = 1.8

    def speed(self):
        base = self.inner.speed()
        return base * self.FACTOR if self._active() else base