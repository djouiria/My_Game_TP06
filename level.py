from dataclasses import dataclass, field


@dataclass
class MonsterSpot:
    """Where a monster appears. x, y are ratios (0..1) of the screen size."""
    kind: str        # "zombie" / "dragon" / "robot" (a Factory Method key)
    x: float         # horizontal center
    y: float         # top


@dataclass
class Level:
    """The final product: everything that defines one game level."""
    name: str = "level"
    background: str = None            # picture path (None = default one)
    monsters: list = field(default_factory=list)   # extra monsters (MonsterSpot)

    # Weapon. None = keep the value of the monster profile.
    ammo: int = None
    infinite_ammo: bool = None
    bullets_allowed: int = 3
    bullet_speed: float = 7

    # Rewards.
    win_reward: int = 1000
    ammo_bonus: int = 50
    hit_points: int = 10