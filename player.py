from character import Character
from cards import Deck, Card
from items import Item


class Player(Character):
    """Clasa de bază pentru personajele controlate de jucător."""

    ability_description: str = ""

    def __init__(self, name: str, hp: int = 20, gold: int = 100):
        super().__init__(name, hp, gold)
        self.inventory: list = []

    def reset_abilities(self) -> None:
        """Resetează abilitățile la începutul unei runde noi."""
        pass

    def add_item(self, item: Item) -> None:
        """Adaugă un item câștigat în inventar."""
        self.inventory.append(item)

    def get_item(self, name: str):
        """Returnează itemul cu numele dat sau None dacă nu există în inventar."""
        for item in self.inventory:
            if item.name == name:
                return item
        return None

    def reset_items(self) -> None:
        """Reactivează toate itemele la începutul unui meci nou."""
        for item in self.inventory:
            item.used_this_match = False


class Paladin(Player):
    """Paladin. Channel Divinity: la bust primește o mână nouă (o dată pe rundă)."""

    ability_description = "Channel Divinity: la bust primesti o mana noua (o data pe runda)"

    def __init__(self, gold: int = 100):
        super().__init__("Paladin", gold=gold)
        self.channel_divinity_available: bool = True

    def reset_abilities(self) -> None:
        """Reactivează Channel Divinity la începutul unei runde noi."""
        self.channel_divinity_available = True

    def use_channel_divinity(self) -> bool:
        """Golește mâna pentru a scăpa de bust. Poate fi folosit o singură dată pe rundă."""
        if self.channel_divinity_available:
            self.clear_hand()
            self.channel_divinity_available = False
            return True
        return False


class ElfJucator(Player):
    """Elf arcaș jucabil. Cu un 7 în mână poate vedea următoarea carte din pachet."""

    ability_description = "Ochi ager: cu un 7 in mana, vezi oricand urmatoarea carte din pachet"

    def __init__(self, gold: int = 100):
        super().__init__("Elf arcas", gold=gold)

    def has_seven(self) -> bool:
        """Returnează True dacă elful are un 7 în mână."""
        for card in self.hand:
            if card.value == "7":
                return True
        return False


class PiticJucator(Player):
    """Pitic războinic jucabil. Cu un Rege în mână, rezistă o dată la bust."""

    ability_description = "Rezistenta: la bust cu un Rege, scoti cea mai mare carte (o data pe runda)"

    def __init__(self, gold: int = 100):
        super().__init__("Pitic razboinic", gold=gold)
        self.resistance_available: bool = True

    def reset_abilities(self) -> None:
        """Reactivează rezistența la începutul unei runde noi."""
        self.resistance_available = True

    def has_king(self) -> bool:
        """Returnează True dacă piticul are un Rege în mână."""
        for card in self.hand:
            if card.value == "Rege":
                return True
        return False

    def use_resistance(self):
        """Scoate cea mai mare carte din mână la bust. Returnează cartea scoasă sau None."""
        if self.resistance_available and self.has_king():
            cea_mai_mare = max(self.hand, key=lambda card: card.get_numeric_value())
            self.hand.remove(cea_mai_mare)
            self.resistance_available = False
            return cea_mai_mare
        return None


class HotJucator(Player):
    """Hoț jucabil. Bagă Jokeri în pachet și fură când trage un Joker."""

    ability_description = "Jokeri: 4 Jokeri intra in pachet; cu un Joker tras, furi o carte buna"

    def __init__(self, gold: int = 100):
        super().__init__("Hot", gold=gold)

    def add_jokers(self, deck: Deck) -> None:
        """Strecoară 4 Jokeri în pachet și îl reamestecă."""
        for _ in range(4):
            deck.cards.append(Card("Special", "Joker"))
        deck.shuffle()

    def steal_best_card(self, victim) -> str:
        """Fură din mâna victimei cartea care îl apropie cel mai mult de 21. Returnează mesajul."""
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
            return f"Joker! Furi {cea_mai_buna}!"
        return "Joker! Dar nu ai ce fura."
