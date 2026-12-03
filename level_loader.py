import pygame

from level_builder import StandardLevelBuilder, LevelDirector


class LevelLoader:
    """Builds the level with the Director and applies it to the game."""

    def __init__(self, settings, screen, background, extras):
        self.settings = settings
        self.screen = screen
        self.background = background
        self.extras = extras
        self.default_image = background.image
        self.director = LevelDirector(StandardLevelBuilder())
        self.current = None

    def load(self, level_number):
        level = self.director.build_for(level_number)
        self.current = level
        self._apply_background(level)
        self._apply_settings(level)
        self._place_monsters(level)
        return level

    def _apply_background(self, level):
        image = self.default_image
        if level.background:
            try:
                loaded = pygame.image.load(level.background).convert()
                image = pygame.transform.smoothscale(
                    loaded, self.default_image.get_size())
            except (pygame.error, FileNotFoundError):
                print("LevelLoader: '%s' not found, using the default background"
                      % level.background)
        self.background.set_image(image)

    def _apply_settings(self, level):
        s = self.settings
        if level.ammo is not None:
            s.ammo_limit = level.ammo
        if level.infinite_ammo is not None:
            s.infinite_ammo = level.infinite_ammo
        s.bullets_allowed = level.bullets_allowed
        s.bullet_speed_factor = level.bullet_speed
        s.win_reward = level.win_reward
        s.ammo_bonus = level.ammo_bonus
        s.hit_points = level.hit_points

    def _place_monsters(self, level):
        self.extras.clear()
        for spot in level.monsters:
            self.extras.place(spot.kind, spot.x, spot.y)