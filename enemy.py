class Enemy:
    def __init__(self, name, data):
        self.data = data
        self.name = name
        self.health = data.get("Health")
        self.damage = data.get("Damage")

    def __repr__(self):
        return f"Enemy: ('{self.name}', {self.health}, {self.damage})"
