import pygame

import theme


class ScrollingBackground:
    """Draws the background picture moving down (two copies stacked)."""

    def __init__(self, screen, image, speed=5):
        self.screen = screen
        self.image = image
        self.speed = speed
        self.height = image.get_height()
        self.y = 0

    def set_image(self, image):
        self.image = image
        self.height = image.get_height()
        self.y = 0

    def draw(self):
        self.y += self.speed
        if self.y >= self.height:
            self.y -= self.height
        self.screen.blit(self.image, (0, self.y))
        self.screen.blit(self.image, (0, self.y - self.height))


class Renderer:
    """Draws EVERYTHING on the screen, once per frame (the View).

    The game objects (Hero, Monster, Bullet, MonsterFire) only hold
    position, health and movement. How they look is decided here and in theme.py.
    """

    def __init__(self, screen, stats, background, hud, hero, monster,
                 bullets, play_button, waves=None, extras=None, overlays=None):
        self.waves = waves          # level 3 (flying monsters), optional
        self.extras = extras        # monsters created on demand, optional
        self.overlays = overlays or []
        self.screen = screen
        self.stats = stats
        self.background = background
        self.hud = hud
        self.hero = hero
        self.monster = monster
        self.bullets = bullets
        self.play_button = play_button

        self.bullet_picture = self._load_bullet_picture()

        # The hero's bullets have the main color of the hero's picture.
        if getattr(theme, "BULLET_FOLLOWS_HERO_COLOR", True):
            self.bullet_color = self._dominant_color(
                hero.images.default, theme.BULLET_COLOR)
        else:
            self.bullet_color = theme.BULLET_COLOR

    # ------------------------------------------------------------------
    # The frame
    # ------------------------------------------------------------------
    def draw(self):
        self.background.draw()

        for bullet in self.bullets.sprites():
            self._draw_bullet(bullet)
        for fire in self.monster.fires.sprites():
            self._draw_fireball(fire)

        self._draw_sprite(self.hero)
        if self.waves and self.waves.active:
            for shot in self.waves.arrows.sprites():        # level 3 arrows
                self._draw_fireball(shot)
            for enemy in self.waves.enemies.sprites():      # level 3
                self._draw_sprite(enemy)
        else:
            self._draw_sprite(self.monster)                 # levels 1-2
            self._draw_health_bar(self.monster)

        if self.extras:                                     # created on demand
            for extra in self.extras.monsters.sprites():
                for fire in extra.fires.sprites():
                    self._draw_fireball(fire)
                self._draw_sprite(extra)
                self._draw_health_bar(extra)

        self.hud.show()

        for overlay in self.overlays:                       # panels, rewards...
            overlay.draw()

        if self.stats.state != "playing":
            self.play_button.draw_button()

        pygame.display.flip()

    # ------------------------------------------------------------------
    # How each object looks
    # ------------------------------------------------------------------
    def _draw_sprite(self, sprite):
        """The hero and the monster: their current picture at their position."""
        self.screen.blit(sprite.image, sprite.rect)

    def _draw_health_bar(self, monster):
        """A small health bar above the monster. It goes down when it is hit."""
        if self.stats.state != "playing" or monster.max_health <= 0:
            return

        ratio = max(0.0, min(1.0, monster.health / monster.max_health))
        width = max(50, min(monster.rect.width, 140))
        bar = pygame.Rect(0, 0, width, 10)
        bar.midbottom = (monster.rect.centerx, monster.rect.top - 6)

        # Color: green when full, red when almost empty.
        full, low = theme.HEALTH_BAR_FULL_COLOR, theme.HEALTH_BAR_LOW_COLOR
        color = tuple(int(low[i] + (full[i] - low[i]) * ratio) for i in range(3))

        pygame.draw.rect(self.screen, theme.HEALTH_BAR_BACK_COLOR, bar,
                         border_radius=5)
        fill = bar.copy()
        fill.width = int(bar.width * ratio)
        if fill.width > 0:
            pygame.draw.rect(self.screen, color, fill, border_radius=5)
        pygame.draw.rect(self.screen, theme.HEALTH_BAR_BORDER_COLOR, bar, 2,
                         border_radius=5)

    def _draw_bullet(self, bullet):
        """A picture if theme.BULLET_IMAGE is set, otherwise a ball in the hero's color."""
        if self.bullet_picture:
            self.screen.blit(self.bullet_picture, bullet.rect)
        else:
            pygame.draw.ellipse(self.screen, self.bullet_color, bullet.rect)

    def _draw_fireball(self, fire):
        """Fireballs, colored shots and arrows shot by the monsters."""
        if getattr(fire, "style", "") == "arrow":
            self._draw_arrow_shot(fire)
            return
        colors = getattr(fire, "colors", None)
        outer, inner = colors or (theme.FIREBALL_OUTER_COLOR,
                                  theme.FIREBALL_INNER_COLOR)
        pygame.draw.ellipse(self.screen, outer, fire.rect)
        pygame.draw.ellipse(self.screen, inner, fire.rect.inflate(-10, -10))

    def _draw_arrow_shot(self, fire):
        """An arrow pointing in the direction it flies."""
        shaft = getattr(theme, "ARROW_COLOR", (220, 220, 220))
        point = getattr(theme, "ARROW_HEAD_COLOR", (255, 90, 60))
        dx, dy = fire.dir
        px, py = -dy, dx                       # perpendicular direction
        cx, cy = fire.rect.center
        length = 20

        tail = (cx - dx * length, cy - dy * length)
        head = (cx + dx * length, cy + dy * length)
        base = (cx + dx * (length - 10), cy + dy * (length - 10))

        pygame.draw.line(self.screen, shaft, tail, head, 3)
        pygame.draw.polygon(self.screen, point,
                            [head,
                             (base[0] + px * 6, base[1] + py * 6),
                             (base[0] - px * 6, base[1] - py * 6)])
        for sign in (1, -1):                   # the two feathers
            pygame.draw.line(self.screen, shaft, tail,
                             (tail[0] + dx * 8 + px * 5 * sign,
                              tail[1] + dy * 8 + py * 5 * sign), 2)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _dominant_color(surface, fallback):
        """The main color of a picture (ignores transparent, white and dark pixels)."""
        buckets = {}
        width, height = surface.get_size()
        for x in range(width):
            for y in range(height):
                r, g, b, a = surface.get_at((x, y))
                if a < 200:
                    continue
                if min(r, g, b) > 200 or max(r, g, b) < 60:
                    continue
                key = (r // 32, g // 32, b // 32)
                count, sr, sg, sb = buckets.get(key, (0, 0, 0, 0))
                buckets[key] = (count + 1, sr + r, sg + g, sb + b)
        if not buckets:
            return fallback
        count, sr, sg, sb = max(buckets.values())
        return (sr // count, sg // count, sb // count)

    @staticmethod
    def _load_bullet_picture():
        """The bullet picture from the theme, or None (draw a ball)."""
        if not theme.BULLET_IMAGE:
            return None
        try:
            image = pygame.image.load(theme.BULLET_IMAGE).convert_alpha()
            return pygame.transform.smoothscale(image, theme.BULLET_SIZE)
        except (pygame.error, FileNotFoundError) as error:
            print("Renderer: could not load '%s' (%s)" % (theme.BULLET_IMAGE, error))
            return None
