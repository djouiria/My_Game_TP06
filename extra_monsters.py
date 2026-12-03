import pygame
from pygame.sprite import Group

from monster_factory import get_creator


class ExtraMonsters:
    """Monsters created on demand during the game (Factory Method).

    Keys: 1 = Zombie, 2 = Dragon, 3 = Robot.
    Many types can live in the same session at the same time.
    """

    KEYS = {
        pygame.K_1: "zombie",
        pygame.K_2: "dragon",
        pygame.K_3: "robot",
    }
    MAX_MONSTERS = 4        # never more than this at the same time
    HIT_POINTS = 10         # score for every bullet that hits
    KILL_POINTS = 100       # score for killing one extra monster

    def __init__(self, settings, screen, stats, flow, hero, bullets):
        self.settings = settings
        self.screen = screen
        self.stats = stats
        self.flow = flow
        self.hero = hero
        self.bullets = bullets
        self.monsters = Group()
        self._was_down = set()

    # ------------------------------------------------------------------
    # Creation (uses the factory)
    # ------------------------------------------------------------------
    def spawn(self, kind):
        if len(self.monsters) >= self.MAX_MONSTERS:
            return None
        creator = get_creator(kind, self.settings, self.screen, self.hero)
        return creator.spawn(self.monsters)

    def place(self, kind, x_ratio, y_ratio):
        """Create a monster at a given position (used by the level Builder)."""
        creator = get_creator(kind, self.settings, self.screen, self.hero)
        monster = creator.spawn(self.monsters)

        rect = self.screen.get_rect()
        monster.home_y = int(y_ratio * rect.height)
        x = x_ratio * rect.width - monster.rect.width / 2
        monster.x = max(0.0, min(x, rect.width - monster.rect.width))
        monster.y = float(monster.home_y)
        monster.rect.x = int(monster.x)
        monster.rect.y = int(monster.y)
        monster.entrance.active = False      # it starts exactly at this position
        return monster

    def poll_keys(self):
        """Spawn a monster when a key is pressed (once per press)."""
        pressed = pygame.key.get_pressed()
        for key, kind in self.KEYS.items():
            if pressed[key]:
                if key not in self._was_down:
                    self._was_down.add(key)
                    self.spawn(kind)
            else:
                self._was_down.discard(key)

    def clear(self):
        for monster in self.monsters.sprites():
            monster.fires.empty()
        self.monsters.empty()

    # ------------------------------------------------------------------
    # Update + collisions
    # ------------------------------------------------------------------
    def update(self):
        self._update_bullets()
        if self.stats.state != "playing":
            return
        self._update_monsters()

    def _update_bullets(self):
        for monster in self.monsters.copy():
            hits = pygame.sprite.spritecollide(monster, self.bullets, True)
            if not hits:
                continue
            self.flow.add_points(len(hits) * self.HIT_POINTS)
            monster.take_damage(len(hits))
            if monster.is_dead:
                monster.fires.empty()
                monster.kill()
                self.flow.add_points(self.KILL_POINTS)

    def _update_monsters(self):
        for monster in self.monsters.copy():
            monster.update(self.bullets, self.hero)

            if pygame.sprite.collide_rect(self.hero, monster):
                if self._hero_died_after_hit():
                    return

            for fire in monster.fires.copy():
                if pygame.sprite.collide_rect(self.hero, fire):
                    fire.kill()
                    if self._hero_died_after_hit():
                        return

    def _hero_died_after_hit(self):
        if self.hero.take_damage() and self.hero.health <= 0:
            self.flow.lose_game()
            return True
        return False