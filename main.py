from player import Paladin
from enemy import Elf, Dwarf, Thief
from game import Game
from items import Item


def main() -> None:
    """Creează personajele și pornește progresia de meciuri: Elf -> Pitic -> Hoț."""
    paladin = Paladin()
    adversari = [Elf(), Dwarf(), Thief()]
    recompense = {
        "Elf arcas": Item("Ochiul Elfului", "vezi următoarea carte din pachet, o dată pe meci"),
        "Pitic razboinic": Item("Scutul Piticului", "scoți cea mai mare carte la bust, o dată pe meci"),
    }

    for adversar in adversari:
        print(f"\n=== {paladin.name} (tu) vs {adversar.name} ===")
        if paladin.inventory:
            print("Inventar:", ", ".join([str(item) for item in paladin.inventory]))

        joc = Game(paladin, adversar)
        castigat = joc.play_match()

        if not castigat:
            print("\nJocul s-a terminat. Mai mult noroc data viitoare!")
            return

        item = recompense.get(adversar.name)
        if item is not None:
            paladin.add_item(item)
            print(f"\nAi primit un item: {item.name} ({item.description})!")

    print("\nFELICITĂRI! Ai învins toți adversarii!")


if __name__ == "__main__":
    main()
