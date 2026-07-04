from cards import Deck
from player import Player, Paladin
from enemy import Enemy


class Game:
    """Coordonează un meci de blackjack între paladin și un adversar."""

    def __init__(self, player: Player, enemy: Enemy):
        self.player = player
        self.enemy = enemy
        self.deck = Deck()
        self.deck.shuffle()

    def deal_initial_cards(self) -> None:
        """Împarte câte 2 cărți fiecăruia la începutul mâinii."""
        for _ in range(2):
            self.player.add_card(self.deck.deal())
            self.enemy.add_card(self.deck.deal())

    def player_turn(self) -> None:
        """Tura jucătorului: trage, se oprește, folosește iteme sau abilități la bust."""
        while True:
            score = self.player.calculate_score()
            print(f"\nCărțile tale ({score}):")
            for card in self.player.hand:
                print(f"  - {card}")

            if self.player.is_busted():
                if self._try_bust_saves():
                    continue
                break

            ochi = self.player.get_item("Ochiul Elfului")
            optiuni = "d/n"
            if ochi and not ochi.used_this_match:
                optiuni += ", v = Ochiul Elfului"
            alegere = input(f"Mai tragi o carte? ({optiuni}): ").lower()
            if alegere == "v" and ochi and not ochi.used_this_match:
                ochi.used_this_match = True
                print(f"Ochiul Elfului: următoarea carte este {self.deck.cards[-1]}.")
            elif alegere == "d":
                self.player.add_card(self.deck.deal())
            else:
                break

    def _try_bust_saves(self) -> bool:
        """La bust, oferă Scutul Piticului și Channel Divinity. Returnează True dacă a scăpat."""
        scut = self.player.get_item("Scutul Piticului")
        if scut and not scut.used_this_match:
            print("Scutul Piticului: scoate cea mai mare carte din mână (o dată pe meci).")
            if input("Ai BUST! Folosești Scutul Piticului? (d/n): ").lower() == "d":
                scut.used_this_match = True
                cea_mai_mare = max(self.player.hand, key=lambda c: c.get_numeric_value())
                self.player.hand.remove(cea_mai_mare)
                print(f"Scutul Piticului! Scoți {cea_mai_mare}.")
                return True

        if isinstance(self.player, Paladin) and self.player.channel_divinity_available:
            print("Channel Divinity: golește mâna și primești 2 cărți noi (o dată pe rundă).")
            if input("Ai BUST! Folosești Channel Divinity? (d/n): ").lower() == "d":
                self.player.use_channel_divinity()
                self.player.add_card(self.deck.deal())
                self.player.add_card(self.deck.deal())
                print("Channel Divinity! Primești o mână nouă.")
                return True
        return False

    def enemy_turn(self) -> None:
        """Tura adversarului: trage automat. Hoțul are logică specială cu Jokeri."""
        from enemy import Thief
        if isinstance(self.enemy, Thief):
            self.enemy.add_jokers(self.deck)
            self.enemy.play_turn_with_steal(self.deck, self.player)
        else:
            self.enemy.play_turn(self.deck)
        print(f"\n{self.enemy.name} s-a oprit la {self.enemy.calculate_score()}.")

    def determine_winner(self) -> str:
        """Compară scorurile și returnează câștigătorul: 'player', 'enemy' sau 'tie'."""
        player_score = self.player.calculate_score()
        enemy_score = self.enemy.calculate_score()

        if player_score > 21:
            return "enemy"
        if enemy_score > 21:
            return "player"
        if player_score > enemy_score:
            return "player"
        if enemy_score > player_score:
            return "enemy"
        return "tie"

    def play_hand(self) -> str:
        """Joacă o mână completă și returnează rezultatul."""
        self.deal_initial_cards()
        self.player_turn()
        if not self.player.is_busted():
            self.enemy_turn()
        result = self.determine_winner()
        self._announce_result(result)
        return result

    def _announce_result(self, result: str) -> None:
        """Afișează rezultatul mâinii."""
        player_score = self.player.calculate_score()
        enemy_score = self.enemy.calculate_score()
        print(f"\n--- Rezultat ---")
        print(f"Tu: {player_score}  |  {self.enemy.name}: {enemy_score}")

        if result == "player":
            print("Ai câștigat mâna!")
        elif result == "enemy":
            print(f"{self.enemy.name} a câștigat mâna.")
        else:
            print("Remiză! Nimeni nu câștigă.")

    def _ask_bet(self) -> int:
        """Cere un pariu valid: minim 10, divizibil cu 10, în limita gold-ului."""
        while True:
            raspuns = input(f"Cât pariezi? (ai {self.player.gold} gold): ")
            try:
                pariu = int(raspuns)
            except ValueError:
                print("  Trebuie să introduci un număr.")
                continue

            if pariu < 10:
                print("  Pariul minim e 10.")
            elif pariu % 10 != 0:
                print("  Pariul trebuie să fie divizibil cu 10.")
            elif pariu > self.player.gold:
                print("  Nu ai atât gold.")
            else:
                return pariu

    def play_match(self) -> bool:
        """Joacă un meci best-of-5. Returnează True dacă jucătorul a câștigat meciul."""
        gold_la_inceput = self.player.gold
        player_wins = 0
        enemy_wins = 0
        self.player.reset_items()

        while player_wins < 3 and enemy_wins < 3:
            if self.player.gold < 10:
                print(f"\n Ai rămas fără gold!")
                raspuns = input("Vrei să reîncerci meciul? (d/n): ").lower()
                if raspuns == "d":
                    self.player.gold = gold_la_inceput
                    player_wins = 0
                    enemy_wins = 0
                    print(f"Meci reluat. Ai din nou {self.player.gold} gold.\n")
                    continue
                else:
                    return False

            print(f"\n===== Scor meci: Tu {player_wins} - {enemy_wins} {self.enemy.name} =====")

            self.player.clear_hand()
            self.enemy.clear_hand()
            self.player.reset_abilities()
            self.deck = Deck()
            self.deck.shuffle()

            pariu = self._ask_bet()
            result = self.play_hand()

            if result == "player":
                self.player.gold += pariu
                self.enemy.gold -= pariu
                player_wins += 1
            elif result == "enemy":
                self.player.gold -= pariu
                self.enemy.gold += pariu
                enemy_wins += 1
            else:
                print("Mâna se rejoacă.")

        if player_wins == 3:
            print(f"\n Ai câștigat meciul împotriva {self.enemy.name}!")
        else:
            print(f"\n {self.enemy.name} te-a învins.")
        return player_wins == 3
