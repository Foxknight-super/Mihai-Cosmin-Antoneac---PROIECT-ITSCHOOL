from character import Character


class Player(Character):
    """Paladinul controlat de jucător."""

    def __init__(self, name: str, hp: int = 20, gold: int = 100):
        super().__init__(name, hp, gold)
        self.channel_divinity_available: bool = True

    def reset_abilities(self) -> None:
        """Resetează abilitățile la începutul unei runde noi."""
        self.channel_divinity_available = True

    def use_channel_divinity(self) -> bool:
        """Golește mâna pentru a scăpa de bust. Poate fi folosit o singură dată pe rundă."""
        if self.channel_divinity_available:
            self.clear_hand()
            self.channel_divinity_available = False
            return True
        return False
