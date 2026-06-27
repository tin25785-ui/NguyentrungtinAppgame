class Card:
    def __init__(self, value, suit):
        self.value = value  # '3', '10', 'J', 'A'...
        self.suit = suit    # '♠', '♣', '♦', '♥'
        self.id = f"{value}{suit}"

    def __str__(self):
        return self.id

    def __repr__(self):
        return self.id

    def __eq__(self, other):
        if isinstance(other, Card):
            return self.id == other.id
        return self.id == str(other)

    def __hash__(self):
        return hash(self.id)

    def is_red(self):
        return self.suit in ['♦', '♥']
