import pygame
import os
from cards import Deck, Card
from player import Paladin, ElfJucator, PiticJucator, HotJucator
from enemy import Elf, Dwarf, Thief
from items import Item


# Căi către folderul de assets
FOLDER_PROIECT = os.path.dirname(os.path.abspath(__file__))
FOLDER_ASSETS = os.path.join(FOLDER_PROIECT, "assets")

# Mapare culori cu diacritice -> nume fișier fără diacritice
CULORI_FISIER = {
    "Frunză": "frunza",
    "Cruce": "cruce",
    "Romb": "romb",
    "Inimă": "inima",
}

# Culori RGB
VERDE_MASA = (53, 101, 77)
ALB = (255, 255, 255)
GRI_BUTON = (70, 70, 70)
NEGRU = (0, 0, 0)
GALBEN = (240, 210, 80)

# Fișiere imagine pentru fiecare adversar
IMAGINI_ADVERSARI = {
    "Elf arcas": "elf.png",
    "Pitic razboinic": "pitic.png",
    "Hot": "hot.png",
}

# Fișiere imagine pentru personajele jucabile
IMAGINI_PERSONAJE = {
    "Paladin": "paladin.png",
    "Elf arcas": "elf.png",
    "Pitic razboinic": "pitic.png",
    "Hot": "hot.png",
}

# Personajele jucabile
PERSONAJE = [Paladin, ElfJucator, PiticJucator, HotJucator]
NUME_PERSONAJE = ["Paladin", "Elf arcas", "Pitic razboinic", "Hot"]

# Abilitățile adversarilor, afișate la alegerea luptei
DESCRIERI_ADVERSARI = {
    "Elf arcas": "Trage pana la 17. Cu un 7 in mana, vede cartea urmatoare si evita bust-ul.",
    "Pitic razboinic": "Trage pana la 17. Cu un Rege in mana, rezista o data la bust.",
    "Hot": "Baga Jokeri in pachet si fura cea mai buna carte cand trage un Joker.",
}

# Adversarul echivalent fiecărui personaj (nu te lupți cu tine însuți)
ADVERSAR_CORESPONDENT = {
    "Elf arcas": Elf,
    "Pitic razboinic": Dwarf,
    "Hot": Thief,
}

# Itemele primite după fiecare adversar învins (doar în modul Campanie)
RECOMPENSE = {
    "Elf arcas": Item("Ochiul Elfului", "vezi urmatoarea carte, o data pe meci"),
    "Pitic razboinic": Item("Scutul Piticului", "scoti cea mai mare carte la bust, o data pe meci"),
}


def incarca_imagine_carte(card) -> pygame.Surface:
    """Încarcă și redimensionează imaginea unei cărți pe baza valorii și culorii ei."""
    if card.value == "Joker":
        # Jokerul are o singură imagine, fără culoare
        nume_fisier = "joker.png"
    else:
        valoare = card.value.lower()
        culoare = CULORI_FISIER[card.suit]
        nume_fisier = f"{valoare}_{culoare}.png"
    cale = os.path.join(FOLDER_ASSETS, nume_fisier)
    imagine = pygame.image.load(cale)
    return pygame.transform.scale(imagine, (160, 220))


def deseneaza_mana(ecran, hand, x_start: int, y: int) -> None:
    """Desenează cărțile dintr-o mână, una lângă alta, începând de la (x_start, y)."""
    distanta = 170
    for index, card in enumerate(hand):
        imagine = incarca_imagine_carte(card)
        x = x_start + index * distanta
        ecran.blit(imagine, (x, y))


def deseneaza_text(ecran, text: str, x: int, y: int, font, culoare=ALB) -> None:
    """Desenează un text pe ecran la coordonatele date."""
    imagine_text = font.render(text, True, culoare)
    ecran.blit(imagine_text, (x, y))


def deseneaza_buton(ecran, text: str, rect: pygame.Rect, font) -> None:
    """Desenează un buton cu fundal gri și text centrat."""
    pygame.draw.rect(ecran, GRI_BUTON, rect, border_radius=8)
    imagine_text = font.render(text, True, ALB)
    text_rect = imagine_text.get_rect(center=rect.center)
    ecran.blit(imagine_text, text_rect)


def incepe_mana_noua(jucator, adversar):
    """Resetează mâinile, reîncarcă abilitățile și împarte 2 cărți noi fiecăruia."""
    jucator.clear_hand()
    adversar.clear_hand()
    jucator.reset_abilities()
    pachet_nou = Deck()
    pachet_nou.shuffle()
    # Hoțul jucabil își bagă Jokerii în pachet de la început
    if isinstance(jucator, HotJucator):
        jucator.add_jokers(pachet_nou)
    for _ in range(2):
        jucator.add_card(pachet_nou.deal())
        adversar.add_card(pachet_nou.deal())
    return pachet_nou


def incarca_imagine_personaj(nume_fisier: str, marime: int = 400) -> pygame.Surface:
    """Încarcă și redimensionează imaginea unui personaj din folderul assets."""
    cale = os.path.join(FOLDER_ASSETS, nume_fisier)
    imagine = pygame.image.load(cale)
    return pygame.transform.scale(imagine, (marime, marime))


def item_disponibil(jucator, nume: str) -> bool:
    """Returnează True dacă jucătorul are itemul și nu l-a folosit în acest meci."""
    item = jucator.get_item(nume)
    return item is not None and not item.used_this_match


def salvari_de_bust(jucator) -> bool:
    """Returnează True dacă jucătorul are cel puțin o cale de a scăpa de bust."""
    if isinstance(jucator, Paladin) and jucator.channel_divinity_available:
        return True
    if isinstance(jucator, PiticJucator) and jucator.resistance_available and jucator.has_king():
        return True
    if item_disponibil(jucator, "Scutul Piticului"):
        return True
    return False


# === INIȚIALIZARE ===
pygame.init()

LATIME = 1440
INALTIME = 900

ecran = pygame.display.set_mode((LATIME, INALTIME))
pygame.display.set_caption("RPG Blackjack")

font_mare = pygame.font.Font(None, 48)
font_mic = pygame.font.Font(None, 32)

# Starea jocului - începe pe ecranul de start
# (jucătorul, adversarul și pachetul primesc valori reale la alegerea personajului)
faza = "start"
mod = ""                 # "campanie" sau "libera"
jucator = Paladin()
adversar = Elf()
pachet = Deck()
lista_adversari = []     # clasele adversarilor rămași în campanie
index_adversar = 0

rezultat_text = ""
mesaj_abilitate = ""
mesaj_item = ""
text_ochi = ""
text_pariu = ""
mesaj_pariu = ""
pariu_curent = 0
victorii_eu = 0
victorii_adv = 0

ceas = pygame.time.Clock()

# Butoanele din joc
buton_trage = pygame.Rect(1000, 650, 160, 60)
buton_stai = pygame.Rect(1180, 650, 160, 60)
buton_mana_noua = pygame.Rect(1000, 730, 340, 60)
buton_salvare = pygame.Rect(400, 650, 360, 60)      # Channel Divinity sau Rezistenta
buton_scut = pygame.Rect(400, 730, 360, 60)         # Scutul Piticului (item)
buton_ochi = pygame.Rect(400, 650, 360, 60)         # Ochiul Elfului / Ochi ager

# Butoanele din meniuri
buton_campanie = pygame.Rect(540, 400, 360, 70)
buton_libera = pygame.Rect(540, 530, 360, 70)
buton_meniu = pygame.Rect(540, 560, 360, 60)
butoane_personaje = [pygame.Rect(120, 220 + i * 150, 340, 70) for i in range(4)]
butoane_adversari = [pygame.Rect(120, 260 + i * 170, 340, 70) for i in range(3)]


# === BUCLA PRINCIPALĂ ===
ruleaza = True
while ruleaza:

    # Evenimente
    for eveniment in pygame.event.get():
        if eveniment.type == pygame.QUIT:
            ruleaza = False

        if eveniment.type == pygame.MOUSEBUTTONDOWN:
            pozitie_click = eveniment.pos

            # Ecran start: alegerea modului de joc
            if faza == "start":
                if buton_campanie.collidepoint(pozitie_click):
                    mod = "campanie"
                    faza = "alege_personaj"
                if buton_libera.collidepoint(pozitie_click):
                    mod = "libera"
                    faza = "alege_personaj"

            # Ecran alegere personaj
            elif faza == "alege_personaj":
                for i, rect in enumerate(butoane_personaje):
                    if rect.collidepoint(pozitie_click):
                        jucator = PERSONAJE[i]()
                        victorii_eu = 0
                        victorii_adv = 0
                        if mod == "campanie":
                            # Campania sare peste adversarul echivalent personajului tău
                            exclus = ADVERSAR_CORESPONDENT.get(jucator.name)
                            lista_adversari = [c for c in [Elf, Dwarf, Thief] if c is not exclus]
                            index_adversar = 0
                            adversar = lista_adversari[0]()
                            pachet = incepe_mana_noua(jucator, adversar)
                            faza = "pariu"
                        else:
                            faza = "alege_adversar"

            # Ecran alegere adversar (doar în Luptă liberă)
            elif faza == "alege_adversar":
                disponibili = [c for c in [Elf, Dwarf, Thief]
                               if c is not ADVERSAR_CORESPONDENT.get(jucator.name)]
                for i, rect in enumerate(butoane_adversari[:len(disponibili)]):
                    if rect.collidepoint(pozitie_click):
                        adversar = disponibili[i]()
                        pachet = incepe_mana_noua(jucator, adversar)
                        faza = "pariu"

            # Ecran final: înapoi la meniu
            elif faza == "meci_terminat":
                if buton_meniu.collidepoint(pozitie_click):
                    faza = "start"
                    rezultat_text = ""
                    mesaj_abilitate = ""
                    mesaj_item = ""
                    text_ochi = ""
                    pariu_curent = 0

            # Butoanele din timpul jocului
            else:
                # Buton "Trage"
                if buton_trage.collidepoint(pozitie_click):
                    if faza == "tura_ta":
                        card = pachet.deal()
                        jucator.add_card(card)
                        text_ochi = ""  # cartea văzută a fost trasă
                        # Hoțul jucabil fură când trage un Joker
                        if isinstance(jucator, HotJucator) and card.value == "Joker":
                            mesaj_abilitate = jucator.steal_best_card(adversar)
                        if jucator.is_busted():
                            if salvari_de_bust(jucator):
                                mesaj_abilitate = ""
                                faza = "bust_jucator"
                            else:
                                rezultat_text = "Ai facut BUST! Ai pierdut."
                                jucator.gold -= pariu_curent
                                victorii_adv += 1
                                faza = "rezultat"

                # Buton "Stai" - declanșează tura adversarului
                if buton_stai.collidepoint(pozitie_click):
                    if faza == "tura_ta":
                        text_ochi = ""
                        if isinstance(adversar, Thief):
                            adversar.add_jokers(pachet)
                            adversar.play_turn_with_steal(pachet, jucator)
                        else:
                            adversar.play_turn(pachet)
                        mesaj_abilitate = adversar.mesaj_abilitate
                        adversar.mesaj_abilitate = ""
                        scor_eu = jucator.calculate_score()
                        scor_adv = adversar.calculate_score()
                        if scor_eu > 21:
                            rezultat_text = "Ai facut BUST! Ai pierdut."
                            jucator.gold -= pariu_curent
                            victorii_adv += 1
                        elif scor_adv > 21:
                            rezultat_text = "Adversarul a facut BUST! Ai castigat!"
                            jucator.gold += pariu_curent
                            victorii_eu += 1
                        elif scor_eu > scor_adv:
                            rezultat_text = "Ai castigat!"
                            jucator.gold += pariu_curent
                            victorii_eu += 1
                        elif scor_adv > scor_eu:
                            rezultat_text = "Ai pierdut."
                            jucator.gold -= pariu_curent
                            victorii_adv += 1
                        else:
                            rezultat_text = "Remiza! Mana se rejoaca."
                        faza = "rezultat"

                # Buton "ochi" - Ochi ager (Elf) sau Ochiul Elfului (item)
                if buton_ochi.collidepoint(pozitie_click):
                    if faza == "tura_ta":
                        item = jucator.get_item("Ochiul Elfului")
                        if isinstance(jucator, ElfJucator) and jucator.has_seven():
                            text_ochi = f"Urmatoarea carte: {pachet.cards[-1]}"
                        elif item is not None and not item.used_this_match:
                            item.used_this_match = True
                            text_ochi = f"Urmatoarea carte: {pachet.cards[-1]}"

                # Buton "Mână nouă" - avansează meciul sau trece la adversarul următor
                if buton_mana_noua.collidepoint(pozitie_click):
                    if faza == "rezultat":
                        if victorii_eu == 3:
                            if mod == "campanie":
                                # Primești itemul adversarului învins
                                recompensa = RECOMPENSE.get(adversar.name)
                                if recompensa is not None and jucator.get_item(recompensa.name) is None:
                                    jucator.add_item(recompensa)
                                    mesaj_item = f"Ai primit {recompensa.name}: {recompensa.description}!"
                                if index_adversar < len(lista_adversari) - 1:
                                    index_adversar += 1
                                    adversar = lista_adversari[index_adversar]()
                                    victorii_eu = 0
                                    victorii_adv = 0
                                    jucator.reset_items()
                                    pachet = incepe_mana_noua(jucator, adversar)
                                    rezultat_text = ""
                                    mesaj_abilitate = ""
                                    text_ochi = ""
                                    faza = "pariu"
                                else:
                                    faza = "meci_terminat"
                            else:
                                faza = "meci_terminat"
                        elif victorii_adv == 3:
                            faza = "meci_terminat"
                        else:
                            pachet = incepe_mana_noua(jucator, adversar)
                            rezultat_text = ""
                            mesaj_abilitate = ""
                            text_ochi = ""
                            faza = "pariu"

                # Buton salvare - Channel Divinity (Paladin) sau Rezistenta (Pitic)
                if buton_salvare.collidepoint(pozitie_click):
                    if faza == "bust_jucator":
                        if isinstance(jucator, Paladin) and jucator.channel_divinity_available:
                            jucator.use_channel_divinity()
                            jucator.add_card(pachet.deal())
                            jucator.add_card(pachet.deal())
                            mesaj_abilitate = "Channel Divinity! Mana noua."
                            faza = "tura_ta"
                        elif isinstance(jucator, PiticJucator):
                            carte_scoasa = jucator.use_resistance()
                            if carte_scoasa is not None:
                                mesaj_abilitate = f"Rezistenta! Scoti {carte_scoasa}."
                                faza = "tura_ta"

                # Buton "Scutul Piticului" - item, scoate cea mai mare carte la bust
                if buton_scut.collidepoint(pozitie_click):
                    item = jucator.get_item("Scutul Piticului")
                    if faza == "bust_jucator" and item is not None and not item.used_this_match:
                        item.used_this_match = True
                        cea_mai_mare = max(jucator.hand, key=lambda c: c.get_numeric_value())
                        jucator.hand.remove(cea_mai_mare)
                        mesaj_abilitate = f"Scutul Piticului! Scoti {cea_mai_mare}."
                        faza = "tura_ta"

        # Input pariu de la tastatură
        if eveniment.type == pygame.KEYDOWN:
            if faza == "pariu":
                if eveniment.key == pygame.K_RETURN:
                    if text_pariu.isdigit():
                        valoare = int(text_pariu)
                        if valoare < 10:
                            mesaj_pariu = "Minim 10!"
                        elif valoare % 10 != 0:
                            mesaj_pariu = "Divizibil cu 10!"
                        elif valoare > jucator.gold:
                            mesaj_pariu = "Nu ai atat gold!"
                        else:
                            pariu_curent = valoare
                            text_pariu = ""
                            mesaj_pariu = ""
                            mesaj_item = ""
                            faza = "tura_ta"
                    else:
                        mesaj_pariu = "Introdu un numar!"
                elif eveniment.key == pygame.K_BACKSPACE:
                    text_pariu = text_pariu[:-1]
                else:
                    text_pariu += eveniment.unicode

    # Desenare
    ecran.fill(VERDE_MASA)

    if faza == "start":
        # Ecranul de start: alegerea modului
        deseneaza_text(ecran, "RPG BLACKJACK", 540, 200, font_mare, GALBEN)
        deseneaza_buton(ecran, "Campanie", buton_campanie, font_mare)
        deseneaza_text(ecran, "Invinge adversarii pe rand si castiga iteme", 540, 480, font_mic)
        deseneaza_buton(ecran, "Lupta libera", buton_libera, font_mare)
        deseneaza_text(ecran, "Alege-ti adversarul, fara iteme", 540, 610, font_mic)

    elif faza == "alege_personaj":
        # Ecranul de alegere a personajului, cu abilitățile explicate
        deseneaza_text(ecran, "Alege personajul tau:", 120, 120, font_mare, GALBEN)
        for i, clasa in enumerate(PERSONAJE):
            deseneaza_buton(ecran, NUME_PERSONAJE[i], butoane_personaje[i], font_mare)
            deseneaza_text(ecran, clasa.ability_description, 500, 242 + i * 150, font_mic)

    elif faza == "alege_adversar":
        # Ecranul de alegere a adversarului, cu abilitățile explicate
        deseneaza_text(ecran, "Alege adversarul:", 120, 140, font_mare, GALBEN)
        disponibili = [c for c in [Elf, Dwarf, Thief]
                       if c is not ADVERSAR_CORESPONDENT.get(jucator.name)]
        for i, clasa in enumerate(disponibili):
            nume = clasa().name
            deseneaza_buton(ecran, nume, butoane_adversari[i], font_mare)
            deseneaza_text(ecran, DESCRIERI_ADVERSARI[nume], 500, 282 + i * 170, font_mic)

    elif faza == "pariu":
        # Ecranul de pariu: cei doi luptători, față în față
        imagine_eu = incarca_imagine_personaj(IMAGINI_PERSONAJE[jucator.name], 240)
        ecran.blit(imagine_eu, (80, 300))
        deseneaza_text(ecran, f"{jucator.name} (tu)", 80, 550, font_mic)
        imagine_el = incarca_imagine_personaj(IMAGINI_ADVERSARI[adversar.name], 240)
        ecran.blit(imagine_el, (1120, 300))
        deseneaza_text(ecran, adversar.name, 1120, 550, font_mic)
        deseneaza_text(ecran, f"{jucator.name} (tu) vs {adversar.name}", 400, 230, font_mare, GALBEN)
        deseneaza_text(ecran, f"Gold disponibil: {jucator.gold}", 400, 300, font_mare)
        deseneaza_text(ecran, "Cat pariezi? (minim 10, divizibil cu 10)", 400, 360, font_mare)
        deseneaza_text(ecran, text_pariu + "_", 400, 430, font_mare)
        if mesaj_pariu:
            deseneaza_text(ecran, mesaj_pariu, 400, 500, font_mare)
        deseneaza_text(ecran, "Apasa ENTER ca sa confirmi", 400, 600, font_mare)
        if mesaj_item:
            deseneaza_text(ecran, mesaj_item, 400, 670, font_mic, GALBEN)
        if jucator.inventory:
            inventar = ", ".join([str(item) for item in jucator.inventory])
            deseneaza_text(ecran, f"Inventar: {inventar}", 400, 710, font_mic)

    elif faza == "meci_terminat":
        # Ecran final
        if victorii_eu == 3:
            deseneaza_text(ecran, "AI CASTIGAT!", 540, 380, font_mare, GALBEN)
        else:
            deseneaza_text(ecran, "AI PIERDUT.", 540, 380, font_mare)
        deseneaza_text(ecran, f"Scor final: {victorii_eu} - {victorii_adv}", 540, 440, font_mare)
        deseneaza_buton(ecran, "Inapoi la meniu", buton_meniu, font_mare)

    else:
        # Ecranul de joc principal
        deseneaza_mana(ecran, jucator.hand, 100, 600)

        imagine_adv = incarca_imagine_personaj(IMAGINI_ADVERSARI[adversar.name])
        ecran.blit(imagine_adv, (1000, 150))
        deseneaza_text(ecran, adversar.name, 1100, 560, font_mare)

        deseneaza_text(ecran, f"{jucator.name} (tu)", 100, 560, font_mare)
        scor = jucator.calculate_score()
        deseneaza_text(ecran, f"Scor: {scor}", 100, 840, font_mare)

        deseneaza_mana(ecran, adversar.hand, 100, 100)
        deseneaza_text(ecran, "Adversar", 100, 60, font_mare)

        deseneaza_text(ecran, f"Gold: {jucator.gold}  Pariu: {pariu_curent}", 1000, 60, font_mare)
        deseneaza_text(ecran, f"Meci: {victorii_eu} - {victorii_adv}", 1000, 120, font_mare)

        # Inventarul cu itemele câștigate
        if jucator.inventory:
            inventar = ", ".join([str(item) for item in jucator.inventory])
            deseneaza_text(ecran, f"Inventar: {inventar}", 350, 850, font_mic)

        if rezultat_text:
            deseneaza_text(ecran, rezultat_text, 300, 400, font_mare)

        deseneaza_buton(ecran, "Trage", buton_trage, font_mare)
        deseneaza_buton(ecran, "Stai", buton_stai, font_mare)

        if faza == "rezultat":
            deseneaza_buton(ecran, "Mana noua", buton_mana_noua, font_mare)

        # Butonul de vedere a cărții: abilitatea Elfului sau itemul Ochiul Elfului
        if faza == "tura_ta":
            if isinstance(jucator, ElfJucator) and jucator.has_seven():
                deseneaza_buton(ecran, "Ochi ager (7)", buton_ochi, font_mare)
            elif item_disponibil(jucator, "Ochiul Elfului"):
                deseneaza_buton(ecran, "Ochiul Elfului", buton_ochi, font_mare)
        if text_ochi:
            # Fundal închis ca textul să fie citibil peste orice
            fundal_ochi = pygame.Rect(390, 495, 480, 46)
            pygame.draw.rect(ecran, NEGRU, fundal_ochi, border_radius=8)
            deseneaza_text(ecran, text_ochi, 405, 505, font_mic, GALBEN)

        if faza == "bust_jucator":
            deseneaza_text(ecran, "BUST! Alege cum scapi:", 300, 400, font_mare)
            if isinstance(jucator, Paladin) and jucator.channel_divinity_available:
                deseneaza_buton(ecran, "Channel Divinity", buton_salvare, font_mare)
                deseneaza_text(ecran, "Channel Divinity: mana noua (o data pe runda)", 300, 455, font_mic)
            elif isinstance(jucator, PiticJucator) and jucator.resistance_available and jucator.has_king():
                deseneaza_buton(ecran, "Rezistenta (Rege)", buton_salvare, font_mare)
                deseneaza_text(ecran, "Rezistenta: scoti cea mai mare carte (o data pe runda)", 300, 455, font_mic)
            if item_disponibil(jucator, "Scutul Piticului"):
                deseneaza_buton(ecran, "Scutul Piticului", buton_scut, font_mare)
                deseneaza_text(ecran, "Scutul Piticului: scoti cea mai mare carte (o data pe meci)", 300, 490, font_mic)

        if mesaj_abilitate:
            deseneaza_text(ecran, mesaj_abilitate, 300, 350, font_mare, GALBEN)

    pygame.display.flip()
    ceas.tick(60)


# === ÎNCHIDERE ===
pygame.quit()
