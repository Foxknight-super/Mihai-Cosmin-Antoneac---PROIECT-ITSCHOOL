from player import Player
from enemy import Elf, Dwarf, Thief, Alchemist
from game import Game


def main() -> None:
    """Creează personajele și pornește un meci."""
    paladin = Player("Paladin")
    adversar = Elf()

    print(f"=== {paladin.name} vs {adversar.name} ===")

    joc = Game(paladin, adversar)
    joc.play_match()


if __name__ == "__main__":
    main()
