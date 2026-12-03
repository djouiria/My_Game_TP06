import math

import pygame
from pygame.sprite import Sprite, Group


class AimedShot(Sprite):
    """A shot aimed at the hero at the moment it is fired.

    style = "ball"  -> a round shot (colors can come from the monster)
    style = "arrow" -> an arrow pointing where it flies
    It only holds position and movement: the Renderer draws it.
    """

    def __init__(self, profile, screen, monster, hero, style="ball", colors=None):
        super().__init__()
        self.screen_rect = screen.get_rect()
        self.style = style
        self.colors = colors            # (outer, inner) or None

        size = profile.fire_size
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = monster.rect.center

        dx = hero.rect.centerx - self.rect.centerx
        dy = hero.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy) or 1
        self.dir = (dx / dist, dy / dist)

        speed = profile.fire_speed
        self.vx = self.dir[0] * speed
        self.vy = self.dir[1] * speed
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        if not self.screen_rect.colliderect(self.rect):
            self.kill()


class ProjectileAttack:
    """A monster ability: shoots an AimedShot at the hero every fire_interval ms.

    Same interface as the other abilities: fires, reset(now), update(...).
    """

    FIRST_SHOT_DELAY = 1500

    def __init__(self, profile, screen, style="ball", colors=None):
        self.profile = profile
        self.screen = screen
        self.style = style
        self.colors = colors
        self.fires = Group()
        self.next_shot = 0

    def reset(self, now):
        self.fires.empty()
        self.next_shot = now + self.FIRST_SHOT_DELAY

    def update(self, monster, hero, now):
        if now >= self.next_shot:
            self.fires.add(AimedShot(self.profile, self.screen, monster, hero,
                                     self.style, self.colors))
            self.next_shot = now + self.profile.fire_interval