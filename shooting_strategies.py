import math
from abc import ABC, abstractmethod

import pygame
from pygame.sprite import Sprite

from bullet import Bullet


class DirectedBullet(Sprite):
    """A bullet that flies in any direction (0 degrees = up).

    Only position and movement: the Renderer draws it like any bullet.
    """

    def __init__(self, settings, screen, start, angle_deg):
        super().__init__()
        self.screen_rect = screen.get_rect()
        self.rect = pygame.Rect(0, 0, settings.bullet_width, settings.bullet_height)
        self.rect.center = start

        speed = settings.bullet_speed_factor
        angle = math.radians(angle_deg)
        self.dx = math.sin(angle) * speed
        self.dy = -math.cos(angle) * speed
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        if not self.screen_rect.colliderect(self.rect):
            self.kill()


class ShootingStrategy(ABC):
    """Strategy interface: HOW the hero shoots."""

    label = ""          # name shown on the screen
    ammo_cost = 1       # ammo used by one trigger pull
    cooldown = 0        # ms between shots while the key is held (0 = no auto fire)
    max_on_screen = 3   # a new volley is allowed only below this number of bullets

    def limit(self, settings):
        return self.max_on_screen

    @abstractmethod
    def create_bullets(self, settings, screen, hero):
        """Return the list of new bullets."""


class SingleShot(ShootingStrategy):
    """The original behavior: one bullet."""

    label = "Single"

    def limit(self, settings):
        return settings.bullets_allowed

    def create_bullets(self, settings, screen, hero):
        return [Bullet(settings, screen, hero)]


class BurstFire(ShootingStrategy):
    """Three bullets one after the other (a column)."""

    label = "Burst"
    ammo_cost = 2
    max_on_screen = 9

    def create_bullets(self, settings, screen, hero):
        x, y = hero.rect.midtop
        return [DirectedBullet(settings, screen, (x, y - i * 35), 0)
                for i in range(3)]


class RapidFire(ShootingStrategy):
    """One bullet every 110 ms while the fire key is held."""

    label = "Rapid"
    ammo_cost = 1
    cooldown = 110
    max_on_screen = 12

    def create_bullets(self, settings, screen, hero):
        return [DirectedBullet(settings, screen, hero.rect.midtop, 0)]


class CircularFire(ShootingStrategy):
    """Eight bullets in all directions."""

    label = "Circular"
    ammo_cost = 2
    max_on_screen = 24

    def create_bullets(self, settings, screen, hero):
        return [DirectedBullet(settings, screen, hero.rect.center, angle)
                for angle in range(0, 360, 45)]


STRATEGIES = {
    "single": SingleShot,
    "burst": BurstFire,
    "rapid": RapidFire,
    "circular": CircularFire,
}