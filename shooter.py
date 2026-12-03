import pygame

from shooting_events import ShotPublisher, ShotEvent
from shooting_strategies import STRATEGIES


class Shooter(ShotPublisher):
    """Creates the hero's bullets.

    Strategy (context): the way of shooting is a ShootingStrategy object.
    Observer (subject): after every shot it informs its observers
    (ammunition, sound, information panel).
    """

    def __init__(self, settings, screen, stats, hero, bullets):
        super().__init__()
        self.settings = settings
        self.screen = screen
        self.stats = stats
        self.hero = hero
        self.bullets = bullets

        self.strategy = STRATEGIES["single"]()
        self._next_auto = 0

    def set_strategy(self, name):
        """Change the way of shooting: single, burst, rapid or circular."""
        self.strategy = STRATEGIES[name]()

    def fire(self):
        """Shoot with the current strategy if there is ammo (always, if unlimited)."""
        if self.stats.state != "playing":
            return
        self.hero.start_fire()                       # show the "fire" picture

        strategy = self.strategy
        if not self.settings.infinite_ammo and self.hero.ammo <= 0:
            return
        if len(self.bullets) >= strategy.limit(self.settings):
            return

        new_bullets = strategy.create_bullets(self.settings, self.screen, self.hero)
        self.bullets.add(*new_bullets)
        self._next_auto = pygame.time.get_ticks() + strategy.cooldown

        self.notify(ShotEvent(strategy.label, len(new_bullets), strategy.ammo_cost))

    def update(self):
        """Called every frame: keeps shooting while the key is held (rapid fire)."""
        strategy = self.strategy
        if (strategy.cooldown
                and self.hero.firing
                and self.stats.state == "playing"
                and pygame.time.get_ticks() >= self._next_auto):
            self.fire()