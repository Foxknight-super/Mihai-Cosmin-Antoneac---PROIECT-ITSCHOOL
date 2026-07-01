import pygame
import os
from cards import Deck, Card
from player import Player
from enemy import Elf, Dwarf, Thief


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

# Fișiere imagine pentru fiecare adversar
IMAGINI_ADVERSARI = {
    "Elf arcas": "elf.png",
    "Pitic razboinic": "pitic.png",
    "Hot": "hot.png",
}


def incarca_imagine_carte(card) -> pygame.Surface:
    """Încarcă și redimensionează imaginea unei cărți pe baza valorii și culorii ei."""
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


def incepe_mana_noua(paladin, adversar):
    """Resetează mâinile, reîncarcă abilitățile și împarte 2 cărți noi fiecăruia."""
    paladin.clear_hand()
    adversar.clear_hand()
    paladin.reset_abilities()
    pachet_nou = Deck()
    pachet_nou.shuffle()
    for _ in range(2):
        paladin.add_card(pachet_nou.deal())
        adversar.add_card(pachet_nou.deal())
    return pachet_nou


def incarca_imagine_adversar(nume_fisier: str) -> pygame.Surface:
    """Încarcă și redimensionează imaginea unui adversar din folderul assets."""
    cale = os.path.join(FOLDER_ASSETS, nume_fisier)
    imagine = pygame.image.load(cale)
    return pygame.transform.scale(imagine, (400, 400))


# === INIȚIALIZARE ===
pygame.init()

LATIME = 1440
INALTIME = 900

ecran = pygame.display.set_mode((LATIME, INALTIME))
pygame.display.set_caption("RPG Blackjack")

font_mare = pygame.font.Font(None, 48)

pachet = Deck()
pachet.shuffle()

paladin = Player("Paladin")

# Progresie adversari
clase_adversari = [Elf, Dwarf, Thief]
index_adversar = 0
adversar = clase_adversari[index_adversar]()

# Starea jocului
rezultat_text = ""
mesaj_abilitate = ""
faza = "pariu"
text_pariu = ""
mesaj_pariu = ""
pariu_curent = 0
victorii_eu = 0
victorii_adv = 0

# Împărțire inițială de cărți
for _ in range(2):
    paladin.add_card(pachet.deal())
    adversar.add_card(pachet.deal())

ceas = pygame.time.Clock()

# Dreptunghiurile butoanelor
buton_trage = pygame.Rect(1000, 650, 160, 60)
buton_stai = pygame.Rect(1180, 650, 160, 60)
buton_mana_noua = pygame.Rect(1000, 730, 340, 60)
buton_channel = pygame.Rect(400, 650, 360, 60)


# === BUCLA PRINCIPALĂ ===
ruleaza = True
while ruleaza:

    # Evenimente
    for eveniment in pygame.event.get():
        if eveniment.type == pygame.QUIT:
            ruleaza = False

        if eveniment.type == pygame.MOUSEBUTTONDOWN:
            pozitie_click = eveniment.pos

            # Buton "Trage"
            if buton_trage.collidepoint(pozitie_click):
                if faza == "tura_ta":
                    paladin.add_card(pachet.deal())
                    if paladin.is_busted():
                        if paladin.channel_divinity_available:
                            faza = "bust_paladin"
                        else:
                            rezultat_text = "Ai facut BUST! Ai pierdut."
                            paladin.gold -= pariu_curent
                            victorii_adv += 1
                            faza = "rezultat"

            # Buton "Stai" - declanșează tura adversarului
            if buton_stai.collidepoint(pozitie_click):
                if faza == "tura_ta":
                    if isinstance(adversar, Thief):
                        adversar.add_jokers(pachet)
                        adversar.play_turn_with_steal(pachet, paladin)
                    else:
                        adversar.play_turn(pachet)
                    mesaj_abilitate = adversar.mesaj_abilitate
                    adversar.mesaj_abilitate = ""
                    scor_eu = paladin.calculate_score()
                    scor_adv = adversar.calculate_score()
                    if scor_eu > 21:
                        rezultat_text = "Ai facut BUST! Ai pierdut."
                        paladin.gold -= pariu_curent
                        victorii_adv += 1
                    elif scor_adv > 21:
                        rezultat_text = "Adversarul a facut BUST! Ai castigat!"
                        paladin.gold += pariu_curent
                        victorii_eu += 1
                    elif scor_eu > scor_adv:
                        rezultat_text = "Ai castigat!"
                        paladin.gold += pariu_curent
                        victorii_eu += 1
                    elif scor_adv > scor_eu:
                        rezultat_text = "Ai pierdut."
                        paladin.gold -= pariu_curent
                        victorii_adv += 1
                    else:
                        rezultat_text = "Remiza! Mana se rejoaca."
                    faza = "rezultat"

            # Buton "Mână nouă" - avansează meciul sau trece la adversarul următor
            if buton_mana_noua.collidepoint(pozitie_click):
                if faza == "rezultat":
                    if victorii_eu == 3:
                        if index_adversar < len(clase_adversari) - 1:
                            index_adversar += 1
                            adversar = clase_adversari[index_adversar]()
                            victorii_eu = 0
                            victorii_adv = 0
                            pachet = incepe_mana_noua(paladin, adversar)
                            rezultat_text = ""
                            mesaj_abilitate = ""
                            faza = "pariu"
                        else:
                            faza = "meci_terminat"
                    elif victorii_adv == 3:
                        faza = "meci_terminat"
                    else:
                        pachet = incepe_mana_noua(paladin, adversar)
                        rezultat_text = ""
                        mesaj_abilitate = ""
                        faza = "pariu"

            # Buton "Channel Divinity" - mână nouă după bust
            if buton_channel.collidepoint(pozitie_click):
                if faza == "bust_paladin":
                    paladin.use_channel_divinity()
                    paladin.add_card(pachet.deal())
                    paladin.add_card(pachet.deal())
                    mesaj_abilitate = "Channel Divinity! Mana noua."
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
                        elif valoare > paladin.gold:
                            mesaj_pariu = "Nu ai atat gold!"
                        else:
                            pariu_curent = valoare
                            text_pariu = ""
                            mesaj_pariu = ""
                            faza = "tura_ta"
                    else:
                        mesaj_pariu = "Introdu un numar!"
                elif eveniment.key == pygame.K_BACKSPACE:
                    text_pariu = text_pariu[:-1]
                else:
                    text_pariu += eveniment.unicode

    # Desenare
    ecran.fill(VERDE_MASA)

    if faza == "pariu":
        # Ecran de pariu
        deseneaza_text(ecran, f"Gold disponibil: {paladin.gold}", 400, 300, font_mare)
        deseneaza_text(ecran, "Cat pariezi? (minim 10, divizibil cu 10)", 400, 360, font_mare)
        deseneaza_text(ecran, text_pariu + "_", 400, 430, font_mare)
        if mesaj_pariu:
            deseneaza_text(ecran, mesaj_pariu, 400, 500, font_mare)
        deseneaza_text(ecran, "Apasa ENTER ca sa confirmi", 400, 600, font_mare)

    elif faza == "meci_terminat":
        # Ecran final
        if victorii_eu == 3:
            deseneaza_text(ecran, "AI CASTIGAT MECIUL!", 450, 400, font_mare)
        else:
            deseneaza_text(ecran, "AI PIERDUT MECIUL.", 450, 400, font_mare)
        deseneaza_text(ecran, f"Scor final: {victorii_eu} - {victorii_adv}", 450, 460, font_mare)

    else:
        # Ecran de joc principal
        deseneaza_mana(ecran, paladin.hand, 100, 600)

        imagine_adv = incarca_imagine_adversar(IMAGINI_ADVERSARI[adversar.name])
        ecran.blit(imagine_adv, (1000, 150))
        deseneaza_text(ecran, adversar.name, 1100, 560, font_mare)

        deseneaza_text(ecran, "Cartile tale", 100, 560, font_mare)
        scor = paladin.calculate_score()
        deseneaza_text(ecran, f"Scor: {scor}", 100, 840, font_mare)

        deseneaza_mana(ecran, adversar.hand, 100, 100)
        deseneaza_text(ecran, "Adversar", 100, 60, font_mare)

        deseneaza_text(ecran, f"Gold: {paladin.gold}  Pariu: {pariu_curent}", 1000, 60, font_mare)
        deseneaza_text(ecran, f"Meci: {victorii_eu} - {victorii_adv}", 1000, 120, font_mare)

        if rezultat_text:
            deseneaza_text(ecran, rezultat_text, 300, 400, font_mare)

        deseneaza_buton(ecran, "Trage", buton_trage, font_mare)
        deseneaza_buton(ecran, "Stai", buton_stai, font_mare)

        if faza == "rezultat":
            deseneaza_buton(ecran, "Mana noua", buton_mana_noua, font_mare)

        if faza == "bust_paladin":
            deseneaza_text(ecran, "BUST! Folosesti Channel Divinity?", 300, 400, font_mare)
            deseneaza_buton(ecran, "Channel Divinity", buton_channel, font_mare)

        if mesaj_abilitate:
            deseneaza_text(ecran, mesaj_abilitate, 300, 460, font_mare)

    pygame.display.flip()
    ceas.tick(60)


# === ÎNCHIDERE ===
pygame.quit()
