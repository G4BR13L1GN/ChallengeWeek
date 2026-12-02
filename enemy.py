class Enemy:
    def __init__(self, name: str, data: dict):
        self.data = data
        self.name = name
        self.health = data.get("Health")
        self.damage = data.get("Damage")

    def __repr__(self):
        return f"Enemy: ('{self.name}', {self.health}, {self.damage})"

    def deal_damage(self):
        return self.data.get("Damage")

    def special_attack(self):
        return self.data.get("Effect")
