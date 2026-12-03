import pygame

import theme
from shooting_events import ShotObserver


class ShotPanel(ShotObserver):
    """Information panel (Observer): shows the shooting mode and the shots."""

    def __init__(self, screen, stats, shooter):
        self.screen = screen
        self.stats = stats
        self.shooter = shooter
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 24)
        self.shots = 0
        self._was_playing = False

    def on_shot(self, event):
        self.shots += 1

    def draw(self):
        playing = self.stats.state == "playing"
        if playing and not self._was_playing:
            self.shots = 0                  # a new level: count again
        self._was_playing = playing
        if not playing:
            return

        width, height = self.screen.get_size()

        text = "Mode: %s   Shots: %d" % (self.shooter.strategy.label, self.shots)
        image = self.font.render(text, True, theme.TEXT_COLOR)
        self.screen.blit(image, image.get_rect(bottomright=(width - 12, height - 10)))

        help_text = "4 single | 5 burst | 6 rapid | 7 circular"
        image = self.small.render(help_text, True, theme.TEXT_COLOR)
        self.screen.blit(image, image.get_rect(bottomleft=(12, height - 10)))


class RewardLayer:
    """Draws the falling rewards."""

    def __init__(self, screen, rewards):
        self.screen = screen
        self.rewards = rewards
        self.font = pygame.font.Font(None, 30)

    def draw(self):
        for reward in self.rewards.rewards.sprites():
            center = reward.rect.center
            radius = reward.rect.width // 2
            pygame.draw.circle(self.screen, reward.color, center, radius)
            pygame.draw.circle(self.screen, theme.WHITE, center, radius, 3)
            letter = self.font.render(reward.symbol, True, (20, 20, 20))
            self.screen.blit(letter, letter.get_rect(center=center))


class AbilityPanel:
    """Shows the active abilities, their remaining time and a ring around the hero."""

    def __init__(self, screen, stats, hero):
        self.screen = screen
        self.stats = stats
        self.hero = hero
        self.font = pygame.font.Font(None, 30)

    def draw(self):
        if self.stats.state != "playing":
            return

        now = pygame.time.get_ticks()
        active = self.hero.ability.describe(now)
        if not active:
            return

        names = [name for name, _ in active]
        color = theme.YELLOW if "Invincible" in names else theme.GREEN
        radius = max(self.hero.rect.size) // 2 + 10
        pygame.draw.circle(self.screen, color, self.hero.rect.center, radius, 3)

        y = 140
        for name, seconds in active:
            image = self.font.render("%s: %ds" % (name, seconds), True, color)
            self.screen.blit(image, (12, y))
            y += 28