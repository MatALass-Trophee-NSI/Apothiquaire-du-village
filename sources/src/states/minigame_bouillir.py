#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame
import random
import math


class MinigameBouillirState:
    """
    Jeu ou on doit boullir/Cuir les plantes en restant dans la zone indiquée qui correspond a la bonne température
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 22)

        # Position et vitesse de la flamme
        self.flame_level = 30.0
        self.flame_velocity = 0.0
        self.gravity = -130.0
        self.friction = 0.95
        self.lift_impulse = 65.0

        # Zone de temperature ideale
        self.target_min = 45
        self.target_max = 65
        self.time_required = 4.0
        self.time_in_zone = 0.0
        self.game_time = 0.0

        # Etat du jeu
        self.success = None
        self.result_timer = 0
        self.finished = False

    def handle_event(self, event):
        if self.finished:
            return

        if event.type == pygame.KEYDOWN:
            # Espace pour alimenter le feu
            if event.key == pygame.K_SPACE and self.success is None:
                self.flame_velocity += self.lift_impulse
                if self.flame_velocity > 180:
                    self.flame_velocity = 180

            # Echap pour quitter apres resultat
            elif event.key == pygame.K_ESCAPE and self.success is not None:
                self.finish()

    def update(self, dt):
        if self.finished:
            return

        self.game_time += dt

        if self.success is None:
            # Mise a jour de la physique de la flamme
            self.flame_velocity += self.gravity * dt
            self.flame_velocity *= self.friction
            self.flame_level += self.flame_velocity * dt

            # Gestion des bords
            if self.flame_level <= 0:
                self.flame_level = 0
                self.flame_velocity = 0
            elif self.flame_level >= 100:
                self.flame_level = 100
                self.flame_velocity = -20

            # Verification si on est dans la zone
            in_zone = self.target_min <= self.flame_level <= self.target_max

            if in_zone:
                # On reste dans la zone, on remplit la jauge
                center = (self.target_min + self.target_max) / 2
                distance_du_centre = abs(self.flame_level - center)
                facteur_performance = 1.0 - (distance_du_centre / 20)
                facteur_performance = max(0.5, facteur_performance * 1.2)
                self.time_in_zone += dt * facteur_performance
            else:
                # On sort de la zone, on perd un peu de progression
                self.time_in_zone = max(0, self.time_in_zone - dt * 0.4)

            # Conditions de fin de jeu
            if self.time_in_zone >= self.time_required:
                self.success = True
            if self.game_time > 20:
                self.success = False

        else:
            # Attente avant de quitter
            self.result_timer += dt
            if self.result_timer > 2.0:
                self.finish()

    def render(self, screen):
        screen.fill((0, 0, 0))

        cx = self.game.WIDTH // 2

        # Titre du jeu
        titre = self.font_title.render(f"Cuisson : {self.plante['nom']}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(cx, 30)))

        # Instruction
        instruction = self.font_small.render("Appuyez sur ESPACE pour chauffer", True, (150, 140, 110))
        screen.blit(instruction, instruction.get_rect(center=(cx, 70)))

        # Jauge verticale
        jauge_x = cx - 20
        jauge_y = 120
        jauge_largeur = 40
        jauge_hauteur = 320

        # Fond de la jauge
        pygame.draw.rect(screen, (40, 40, 40), (jauge_x, jauge_y, jauge_largeur, jauge_hauteur))
        pygame.draw.rect(screen, (80, 80, 80), (jauge_x, jauge_y, jauge_largeur, jauge_hauteur), 1)

        # Zone cible (verte)
        zone_haut = jauge_y + (100 - self.target_max) * jauge_hauteur / 100
        zone_hauteur = (self.target_max - self.target_min) * jauge_hauteur / 100
        pygame.draw.rect(screen, (40, 80, 40), (jauge_x, zone_haut, jauge_largeur, zone_hauteur))
        pygame.draw.rect(screen, (80, 140, 80), (jauge_x, zone_haut, jauge_largeur, zone_hauteur), 1)

        # La flamme
        flame_y = jauge_y + jauge_hauteur - (self.flame_level * jauge_hauteur / 100)
        pygame.draw.circle(screen, (220, 100, 40), (jauge_x + jauge_largeur // 2, int(flame_y)), 8)
        pygame.draw.circle(screen, (255, 180, 80), (jauge_x + jauge_largeur // 2, int(flame_y)), 4)

        # Barre de progression
        barre_x = cx - 80
        barre_y = 480
        barre_largeur = 160
        barre_hauteur = 12

        pygame.draw.rect(screen, (40, 40, 40), (barre_x, barre_y, barre_largeur, barre_hauteur))
        progression = (self.time_in_zone / self.time_required) * barre_largeur
        pygame.draw.rect(screen, (100, 180, 100), (barre_x, barre_y, progression, barre_hauteur))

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

    def finish(self):
        if self.finished:
            return
        self.finished = True
        if self.on_complete:
            self.on_complete(self.success)