import random


class Card:
    """Reprezintă o carte de joc cu o culoare și o valoare."""

    def __init__(self, suit: str, value: str):
        self.suit = suit
        self.value = value

    def get_numeric_value(self) -> int:
        """Returnează valoarea numerică a cărții pentru blackjack."""
        if self.value == "Joker":
            return 0
        if self.value in ["Jalet", "Regina", "Rege"]:
            return 10
        elif self.value == "As":
            return 11
        else:
            return int(self.value)

    def __str__(self) -> str:
        """Returnează reprezentarea text a cărții."""
        return f"{self.value} de {self.suit}"


class Deck:
    """Un pachet complet de 52 de cărți."""

    SUITS = ["Frunză", "Cruce", "Romb", "Inimă"]
    VALUES = ["2", "3", "4", "5", "6", "7",
              "8", "9", "10", "Jalet", "Regina", "Rege", "As"]

    def __init__(self):
        self.cards = [Card(suit, value)
                      for suit in self.SUITS
                      for value in self.VALUES]

    def shuffle(self) -> None:
        """Amestecă cărțile aleatoriu."""
        random.shuffle(self.cards)

    def deal(self) -> Card:
        """Scoate și returnează prima carte din pachet."""
        return self.cards.pop()
