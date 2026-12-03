class ToughDamage:
    """Every bullet that hits takes exactly 1 health point.

    It does not depend on the other damage strategies, so the health
    bar always goes down step by step.
    """

    def calculate_damage(self, attack=1):
        return max(1, int(attack))
