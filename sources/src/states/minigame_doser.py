#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame
import random
import math
import sys
import os

"""
C'est le jeu ou on doit doser la bonne quantité de médicament a administrer
"""
class MinigameDoserState:
    """.
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 22)

        # Niveau de remplissage
        self.fill_level = 0
        self.fill_speed = 30

        # Zone cible
        self.target_min = 55
        self.target_max = 75

        # Etat du jeu
        self.is_filling = True
        self.success = None
        self.result_timer = 0

    def resource_path(self, relative_path):
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            # Espace pour arreter de verser
            if event.key == pygame.K_SPACE and self.is_filling:
                self.is_filling = False
                self.success = self.target_min <= self.fill_level <= self.target_max

            # Echap pour quitter apres resultat
            elif event.key == pygame.K_ESCAPE and self.success is not None:
                self.finish()

    def update(self, dt):
        # La jauge monte automatiquement
        if self.is_filling:
            self.fill_level += self.fill_speed * dt
            if self.fill_level >= 100:
                self.fill_level = 100
                self.is_filling = False
                self.success = False

        # Attente avant de quitter
        if self.success is not None:
            self.result_timer += dt
            if self.result_timer > 2:
                self.finish()

    def finish(self):
        if self.on_complete:
            self.on_complete(self.success)
        else:
            self.game.change_state(self.previous_state)

    def render(self, screen):
        screen.fill((0, 0, 0))

        cx = self.game.WIDTH // 2

        # Titre du jeu
        titre = self.font_title.render(f"Dosage : {self.plante.get('nom', 'Plante')}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(cx, 30)))

        # Instruction
        instruction = self.font_small.render("Appuyez sur ESPACE pour arreter", True, (150, 140, 110))
        screen.blit(instruction, instruction.get_rect(center=(cx, 70)))

        # Recipient
        rect_x = cx - 70
        rect_y = 120
        rect_largeur = 140
        rect_hauteur = 320

        # Fond du recipient
        pygame.draw.rect(screen, (40, 40, 40), (rect_x, rect_y, rect_largeur, rect_hauteur))
        pygame.draw.rect(screen, (80, 80, 80), (rect_x, rect_y, rect_largeur, rect_hauteur), 1)

        # Zone cible (verte)
        zone_haut = rect_y + rect_hauteur - (self.target_max * rect_hauteur / 100)
        zone_hauteur = (self.target_max - self.target_min) * rect_hauteur / 100
        pygame.draw.rect(screen, (40, 80, 40), (rect_x, zone_haut, rect_largeur, zone_hauteur))
        pygame.draw.rect(screen, (80, 140, 80), (rect_x, zone_haut, rect_largeur, zone_hauteur), 1)

        # Le liquide
        if self.fill_level > 0:
            hauteur_liquide = (self.fill_level * rect_hauteur) / 100
            y_liquide = rect_y + rect_hauteur - hauteur_liquide

            if self.is_filling:
                couleur = (200, 140, 70)
            else:
                if self.success is None:
                    couleur = (200, 140, 70)
                else:
                    couleur = (100, 180, 100) if self.success else (200, 80, 80)

            pygame.draw.rect(screen, couleur, (rect_x + 5, y_liquide, rect_largeur - 10, hauteur_liquide))

        # Affichage du resultat
        if self.success is not None:
            overlay = pygame.Surface((self.game.WIDTH, self.game.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            if self.success:
                message = "Bravo !"
                couleur = (100, 255, 100)
            else:
                message = "Rate..."
                couleur = (255, 80, 80)

            resultat = self.font_title.render(message, True, couleur)
            screen.blit(resultat, resultat.get_rect(center=(self.game.WIDTH // 2, self.game.HEIGHT // 2)))