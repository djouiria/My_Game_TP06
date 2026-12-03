import pygame
from pygame.sprite import Group

import theme
from settings import Settings
from high_score_storage import HighScoreStorage
from stats import GameStats
from hero_images import HeroImages
from hero import Hero
from monster import Monster
from button import Button
from hud import HUD
from game_flow import GameFlow
from shooter import Shooter
from input_handler import InputHandler
from combat import CombatSystem
from renderer import Renderer, ScrollingBackground
from wave_manager import WaveManager
from wave_combat import WaveCombat
from extra_monsters import ExtraMonsters
from level_loader import LevelLoader
from shooting_events import AmmoObserver, SoundObserver
from reward import RewardManager
from overlays import ShotPanel, RewardLayer, AbilityPanel


def create_screen(settings, background_size):
    """The game is drawn at the background size and pygame scales it."""
    try:
        screen = pygame.display.set_mode(
            background_size, pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:
        screen = pygame.display.set_mode(background_size)
    settings.screen_width, settings.screen_height = background_size
    pygame.display.set_caption(theme.WINDOW_CAPTION)
    return screen


def load_shoot_sound():
    try:
        return pygame.mixer.Sound(theme.SHOOT_SOUND)
    except (pygame.error, FileNotFoundError):
        return None


def run_game():
    pygame.init()
    settings = Settings()

    background_image = pygame.image.load(theme.BACKGROUND_IMAGE)
    screen = create_screen(settings, background_image.get_size())
    shoot_sound = load_shoot_sound()

    # Objects.
    storage = HighScoreStorage()
    stats = GameStats(settings, storage)
    hero = Hero.get_instance(settings, screen, HeroImages())
    monster = Monster(settings, screen)
    bullets = Group()
    play_button = Button(settings, screen)
    waves = WaveManager(settings, screen, hero)      # level 3
    hud = HUD(settings, screen, stats, hero, monster, waves)

    # Systems.
    flow = GameFlow(settings, stats, storage, hud, hero, monster, bullets, waves)
    shooter = Shooter(settings, screen, stats, hero, bullets)       # Strategy + Observer
    inputs = InputHandler(stats, hero, flow, shooter, play_button)
    combat = CombatSystem(stats, flow, hero, monster, bullets)
    wave_combat = WaveCombat(stats, flow, hero, bullets, waves)
    extras = ExtraMonsters(settings, screen, stats, flow, hero, bullets)
    flow.extras = extras

    # Observer: the things that react to a shot.
    shot_panel = ShotPanel(screen, stats, shooter)
    shooter.attach(AmmoObserver(hero, settings))
    shooter.attach(SoundObserver(shoot_sound))
    shooter.attach(shot_panel)

    # Decorator: rewards that give the hero a temporary ability.
    rewards = RewardManager(screen, stats, hero)
    overlays = [RewardLayer(screen, rewards),
                AbilityPanel(screen, stats, hero),
                shot_panel]

    background = ScrollingBackground(screen, background_image,
                                     theme.BACKGROUND_SPEED)
    renderer = Renderer(screen, stats, background,
                        hud, hero, monster, bullets, play_button, waves,
                        extras=extras, overlays=overlays)
    flow.level_loader = LevelLoader(settings, screen, background, extras)

    clock = pygame.time.Clock()
    while True:
        inputs.process()
        if stats.state == "playing":
            shooter.update()                 # rapid fire while the key is held
            hero.update()
            if waves.active:                 # level 3: flying monsters
                wave_combat.update()
            else:                            # levels 1-2: one monster
                combat.update_bullets()
                if stats.state == "playing":
                    combat.update_monster()

            if stats.state == "playing":
                extras.poll_keys()
                extras.update()

        rewards.update()
        renderer.draw()
        clock.tick(60)


if __name__ == "__main__":
    run_game()