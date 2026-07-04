from character import Character
from cards import Deck, Card


class Enemy(Character):
    """Clasa de bază pentru inamici. Trag cărți automat până la un prag."""

    stand_threshold: int = 17

    def __init__(self, name: str, gold: int = 100):
        super().__init__(name, gold=gold)
        self.special_card: str = ""
        self.mesaj_abilitate: str = ""

    def play_turn(self, deck: Deck) -> None:
        """Trage cărți cât timp scorul e sub prag."""
        while self.calculate_score() < self.stand_threshold and deck.cards:
            card = deck.deal()
            self.add_card(card)


class Elf(Enemy):
    """Elf arcaș. Cu un 7 în mână, vede următoarea carte și evită bust-ul."""

    def __init__(self):
        super().__init__("Elf arcas")
        self.special_card = "7"

    def play_turn(self, deck: Deck) -> None:
        """Trage până la prag. Dacă are un 7, evită cartea care ar cauza bust."""
        while self.calculate_score() < self.stand_threshold and deck.cards:
            if self._has_seven() and deck.cards:
                urmatoarea = deck.cards[-1]
                scor_daca_trage = self.calculate_score() + urmatoarea.get_numeric_value()
                if scor_daca_trage > 21:
                    self.mesaj_abilitate = f"{self.name}: vede cartea si evita bust-ul!"
                    break
            card = deck.deal()
            self.add_card(card)

    def _has_seven(self) -> bool:
        """Returnează True dacă elful are un 7 în mână."""
        for card in self.hand:
            if card.value == "7":
                return True
        return False


class Dwarf(Enemy):
    """Pitic războinic. Cu un Rege în mână, poate rezista o dată peste 21."""

    def __init__(self):
        super().__init__("Pitic razboinic")
        self.special_card = "Rege"
        self.resistance_used: bool = False

    def play_turn(self, deck: Deck) -> None:
        """Trage până la prag. Dacă are Rege și face bust, scoate cartea cea mai mare și continuă."""
        super().play_turn(deck)
        if self.is_busted() and not self.resistance_used and self._has_king():
            self._resist()
            super().play_turn(deck)

    def _has_king(self) -> bool:
        """Returnează True dacă piticul are un Rege în mână."""
        for card in self.hand:
            if card.value == "Rege":
                return True
        return False

    def _resist(self) -> None:
        """Scoate cartea cu valoarea cea mai mare din mână."""
        cea_mai_mare = max(self.hand, key=lambda card: card.get_numeric_value())
        self.hand.remove(cea_mai_mare)
        self.resistance_used = True
        self.mesaj_abilitate = f"{self.name}: rezista! Scoate {cea_mai_mare}."


class Thief(Enemy):
    """Hoț. Adaugă Jokeri în pachet și fură cea mai bună carte a adversarului."""

    def __init__(self):
        super().__init__("Hot")
        self.special_card = "Joker"

    def add_jokers(self, deck: Deck) -> None:
        """Strecoară 2 Jokeri în pachet și îl reamestecă."""
        deck.cards.append(Card("Special", "Joker"))
        deck.cards.append(Card("Special", "Joker"))
        deck.shuffle()

    def steal_best_card(self, victim) -> None:
        """Fură din mâna victimei cartea care îl apropie cel mai mult de 21 fără bust."""
        scor_curent = self.calculate_score()
        cea_mai_buna = None
        cel_mai_bun_scor = scor_curent

        for card in victim.hand:
            scor_nou = scor_curent + card.get_numeric_value()
            if scor_nou <= 21 and scor_nou > cel_mai_bun_scor:
                cel_mai_bun_scor = scor_nou
                cea_mai_buna = card

        if cea_mai_buna is not None:
            victim.hand.remove(cea_mai_buna)
            self.add_card(cea_mai_buna)
            self.mesaj_abilitate = f"{self.name}: fura {cea_mai_buna}!"
        else:
            self.mesaj_abilitate = f"{self.name}: trage Joker, dar nu fura nimic."

    def play_turn_with_steal(self, deck: Deck, victim) -> None:
        """Trage cărți până la prag. La fiecare Joker tras, fură o carte de la victimă."""
        while self.calculate_score() < self.stand_threshold and deck.cards:
            card = deck.deal()
            self.add_card(card)
            if card.value == "Joker":
                self.steal_best_card(victim)


class Alchemist(Enemy):
    """Alchimist. Cartea specială este Regina."""

    def __init__(self):
        super().__init__("Alchimist")
        self.special_card = "Regina"
