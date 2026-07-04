from cards import Card


class Character:
    """Clasa de bază pentru toate personajele: paladin și inamici."""

    def __init__(self, name: str, hp: int = 20, gold: int = 100):
        self.name = name
        self.hp = hp
        self.gold = gold
        self.hand: list = []

    def add_card(self, card: Card) -> None:
        """Adaugă o carte în mână."""
        self.hand.append(card)

    def calculate_score(self) -> int:
        """Calculează scorul mâinii. Asul devine 1 dacă depășim 21."""
        score = 0
        aces = 0
        for card in self.hand:
            score += card.get_numeric_value()
            if card.value == "As":
                aces += 1
        while score > 21 and aces > 0:
            score -= 10
            aces -= 1
        return score

    def clear_hand(self) -> None:
        """Golește mâna pentru o rundă nouă."""
        self.hand = []

    def is_busted(self) -> bool:
        """Returnează True dacă scorul depășește 21."""
        return self.calculate_score() > 21
