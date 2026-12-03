from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ShotEvent:
    """What happened: which shooting mode, how many bullets, ammo cost."""
    mode: str
    bullets: int
    ammo_cost: int


class ShotObserver(ABC):
    """Observer interface: anyone who wants to react to a shot."""

    @abstractmethod
    def on_shot(self, event):
        ...


class ShotPublisher:
    """Subject: keeps the list of observers and informs them."""

    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event):
        for observer in list(self._observers):
            observer.on_shot(event)


class AmmoObserver(ShotObserver):
    """Uses up the ammunition when a shot happens."""

    def __init__(self, hero, settings):
        self.hero = hero
        self.settings = settings

    def on_shot(self, event):
        if not self.settings.infinite_ammo:
            self.hero.ammo = max(0, self.hero.ammo - event.ammo_cost)


class SoundObserver(ShotObserver):
    """Plays the shooting sound when a shot happens."""

    def __init__(self, sound):
        self.sound = sound

    def on_shot(self, event):
        if self.sound:
            self.sound.play()