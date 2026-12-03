import random

import pygame
from pygame.sprite import Sprite, Group

import theme
from hero_abilities import Invincible, SpeedBoost, ABILITY_DURATION


class Reward(Sprite):
    """A reward that falls from the top of the screen.

    Only position and movement: the RewardLayer draws it.
    """

    SIZE = 38

    def __init__(self, screen_rect, ability_class, color, symbol, speed=2.5):
        super().__init__()
        self.screen_rect = screen_rect
        self.ability_class = ability_class
        self.color = color
        self.symbol = symbol
        self.speed = speed

        self.rect = pygame.Rect(0, 0, self.SIZE, self.SIZE)
        self.rect.centerx = random.randint(self.SIZE, screen_rect.width - self.SIZE)
        self.rect.bottom = 0
        self.y = float(self.rect.y)

    def update(self):
        self.y += self.speed
        self.rect.y = int(self.y)
        if self.rect.top > self.screen_rect.bottom:
            self.kill()


class RewardManager:
    """Drops a reward from time to time. Catching it gives an ability."""

    # (ability class, color, letter). To add a new ability: add one line here.
    TYPES = [
        (Invincible, theme.YELLOW, "I"),
        (SpeedBoost, theme.GREEN, "S"),
    ]
    SPAWN_MIN = 8000     # ms
    SPAWN_MAX = 14000    # ms

    def __init__(self, screen, stats, hero):
        self.screen_rect = screen.get_rect()
        self.stats = stats
        self.hero = hero
        self.rewards = Group()
        self._playing = False
        self.next_spawn = 0

    def _schedule(self, now):
        self.next_spawn = now + random.randint(self.SPAWN_MIN, self.SPAWN_MAX)

    def update(self):
        now = pygame.time.get_ticks()

        if self.stats.state != "playing":
            self._playing = False
            self.rewards.empty()
            return

        if not self._playing:               # a level just started
            self._playing = True
            self.rewards.empty()
            self._schedule(now)

        if now >= self.next_spawn:
            ability, color, symbol = random.choice(self.TYPES)
            self.rewards.add(Reward(self.screen_rect, ability, color, symbol))
            self._schedule(now)

        self.rewards.update()

        for reward in pygame.sprite.spritecollide(self.hero, self.rewards, True):
            self.hero.add_ability(reward.ability_class, ABILITY_DURATION)