#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame
import os
from src.utils import get_image_path, get_asset_path
import math


class PrologueState:
    """
La premiere scene de prologue + scene de tutoriel.
 Elle permet de poser le contexte du jeu et d'apprendre au comment jouer
    """

    def __init__(self, game):
        self.game = game

        self.font_hint = pygame.font.Font(None, 22)
        self.font_tuto_title = pygame.font.Font(None, 42)
        self.font_tuto_text = pygame.font.Font(None, 28)

        # Animation de fondu
        self.time = 0
        self.fade_alpha = 255  # On commence dans le noir
        self.state = "fade_in"  # fade_in -> show_letter -> show_tutorial -> fade_out -> jeu

        self.charger_image_lettre()
        self.charger_son()

    def charger_image_lettre(self):
        """Charge l'image de la lettre si elle existe, sinon on affichera du texte"""
        try:
            letter_path = get_image_path("ui", "lettre_grandmere.png")

            if os.path.exists(letter_path):
                self.letter_image = pygame.image.load(letter_path).convert_alpha()

                # On redimensionne pour que ca rentre bien a l'ecran
                largeur_max = self.game.WIDTH - 100
                hauteur_max = self.game.HEIGHT - 100

                ratio = min(largeur_max / self.letter_image.get_width(),
                            hauteur_max / self.letter_image.get_height())

                if ratio < 1:
                    nouvelle_largeur = int(self.letter_image.get_width() * ratio)
                    nouvelle_hauteur = int(self.letter_image.get_height() * ratio)
                    self.letter_image = pygame.transform.scale(
                        self.letter_image,
                        (nouvelle_largeur, nouvelle_hauteur)
                    )
            else:
                self.letter_image = None

        except Exception:
            self.letter_image = None

    def charger_son(self):
        """Charge le bruit de la lettre qu'on ouvre"""
        try:
            sound_path = get_asset_path("audio", "sfx", "letter_open.mp3")
            if os.path.exists(sound_path):
                self.letter_sound = pygame.mixer.Sound(sound_path)
                self.letter_sound.set_volume(0.4)
            else:
                self.letter_sound = None
        except:
            self.letter_sound = None

    def handle_event(self, event):
        """Espace ou clic pour passer a l'ecran suivant"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                if self.state == "show_letter":
                    self.state = "show_tutorial"
                elif self.state == "show_tutorial":
                    self.demarrer_fondu_sortant()

            elif event.key == pygame.K_ESCAPE:
                # On zappe tout et on va direct au jeu
                self.aller_au_jeu()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.state == "show_letter":
                self.state = "show_tutorial"
            elif self.state == "show_tutorial":
                self.demarrer_fondu_sortant()

    def update(self, dt):
        self.time += dt

        if self.state == "fade_in":
            # On sort du noir
            self.fade_alpha -= 200 * dt
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.state = "show_letter"

                if self.letter_sound:
                    self.letter_sound.play()

        elif self.state == "fade_out":
            # On retourne dans le noir
            self.fade_alpha += 200 * dt
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.aller_au_jeu()

    def demarrer_fondu_sortant(self):
        self.state = "fade_out"

    def aller_au_jeu(self):
        from src.states.apothicaire import ApothicaireState
        self.game.change_state(ApothicaireState(self.game))

    def render(self, screen):
        screen.fill((20, 15, 10))

        if self.state == "show_letter":
            if self.letter_image:
                rect = self.letter_image.get_rect(center=(self.game.WIDTH // 2, self.game.HEIGHT // 2))
                screen.blit(self.letter_image, rect)
            else:
                self.afficher_lettre_texte(screen)

        elif self.state == "show_tutorial":
            self.afficher_tutoriel(screen)

        # Le fondu par dessus
        if self.fade_alpha > 0:
            fade = pygame.Surface((self.game.WIDTH, self.game.HEIGHT))
            fade.fill((0, 0, 0))
            fade.set_alpha(int(self.fade_alpha))
            screen.blit(fade, (0, 0))

        # Petit texte qui clignote pour dire d'appuyer
        if (self.state == "show_letter" or self.state == "show_tutorial") and self.fade_alpha == 0:
            hint = self.font_hint.render("[ESPACE] Continuer  |  [ESC] Passer", True, (200, 200, 200))
            alpha = abs(pygame.math.Vector2(0, 1).rotate(self.time * 100).y)
            hint.set_alpha(alpha)
            screen.blit(hint, hint.get_rect(center=(self.game.WIDTH // 2, self.game.HEIGHT - 30)))

    def afficher_tutoriel(self, screen):
        """Affiche les regles du jeu"""
        titre = self.font_tuto_title.render("TUTORIEL", True, (255, 220, 150))
        screen.blit(titre, titre.get_rect(center=(self.game.WIDTH // 2, 100)))

        instructions = [
            "QUEL EST LE BUT DU JEU?:",
            "Le but du jeu est de soigner les différents patients qui arriveront au fil des jours",
            " Soignez en le plus possible pour obtenir la meilleure fin",
            "",
            "COMMENT PREPARER UN REMEDE ? :",
            "Choisissez une plante médécinale pour soigner les symptomes.",
            "Ajoutez une plante stabilisatrice pour neutraliser les effets secondaires de la plante médécinale.",
            "",
            "Reussissez les mini-jeux pour obtenir un bon remede!",

        ]

        y = 200
        for ligne in instructions:
            if "plante" in ligne:
                couleur = (150, 255, 150)
            elif "but du jeu" in ligne:
                couleur = (255, 255, 255)
            else:
                couleur = (220, 210, 190)

            texte = self.font_tuto_text.render(ligne, True, couleur)
            screen.blit(texte, texte.get_rect(center=(self.game.WIDTH // 2, y)))
            y += 40

    def afficher_lettre_texte(self, screen):
        """Version texte de la lettre au cas ou l'image manque"""
        font = pygame.font.Font(None, 32)

        lignes = [
            "Mon cher enfant,",
            "",
            "Si tu lis cette lettre, c'est que je ne suis plus de ce monde.",
            "Ne pleure pas pour moi, j'ai vecu une vie longue et pleine.",
            "",
            "Pendant toutes ces annees, j'ai soigne les villageois avec",
            "les plantes medicinales de notre terre.",
            "",
            "Aujourd'hui, c'est a toi de reprendre le flambeau.",
            "",
            "Mon echoppe, mon grimoire, mes connaissances...",
            "Tout cela t'appartient desormais.",
            "",
            "Les villageois ont besoin de toi. Ne les decois pas.",
            "",
            "Avec tout mon amour,",
            "- Grand-mere"
        ]

        y = 100
        for ligne in lignes:
            if ligne:
                texte = font.render(ligne, True, (220, 200, 180))
                screen.blit(texte, texte.get_rect(center=(self.game.WIDTH // 2, y)))
            y += 35