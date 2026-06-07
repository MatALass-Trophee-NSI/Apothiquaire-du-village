#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame
import random


class MinigameSecherState:
    """
    Jeu ou on doit secher les plantes comme le gingembre en suivant les rayons du soleil
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        self.font_title = pygame.font.Font(None, 36)
        self.font_ui = pygame.font.Font(None, 22)

        # Le plateau qu'on deplace
        self.plateau_x = self.game.WIDTH // 2
        self.plateau_largeur = 120
        self.vitesse = 400

        # Le soleil qui bouge
        self.soleil_x = self.game.WIDTH // 2
        self.soleil_largeur = 180
        self.cible_soleil = self.soleil_x
        self.timer_soleil = 0

        # Les jauges
        self.sechage = 0
        self.chaleur = 0

        self.success = None
        self.timer_resultat = 0
        self.fini = False

    def update(self, dt):
        if self.fini:
            return

        if self.success is None:
            # Le soleil bouge tout seul
            self.timer_soleil -= dt
            if self.timer_soleil <= 0:
                self.cible_soleil = random.randint(100, self.game.WIDTH - 100)
                self.timer_soleil = random.uniform(2, 4)

            if self.soleil_x < self.cible_soleil:
                self.soleil_x += 100 * dt
            else:
                self.soleil_x -= 100 * dt

            # On bouge le plateau
            touches = pygame.key.get_pressed()
            if touches[pygame.K_LEFT]:
                self.plateau_x -= self.vitesse * dt
            if touches[pygame.K_RIGHT]:
                self.plateau_x += self.vitesse * dt

            # On reste dans l'ecran
            self.plateau_x = max(self.plateau_largeur // 2,
                                 min(self.game.WIDTH - self.plateau_largeur // 2, self.plateau_x))

            # Est-ce qu'on est sous le soleil ?
            distance = abs(self.plateau_x - self.soleil_x)
            sous_soleil = distance < (self.soleil_largeur // 2)

            if sous_soleil:
                self.chaleur = min(100, self.chaleur + 30 * dt)
                if self.chaleur < 90:
                    self.sechage += 10 * dt
                else:
                    self.sechage += 2 * dt
            else:
                self.chaleur = max(0, self.chaleur - 40 * dt)

            # Fin du jeu
            if self.sechage >= 100:
                self.success = True
            elif self.chaleur >= 100:
                self.success = False

        else:
            self.timer_resultat += dt
            if self.timer_resultat > 2:
                self.finish()

    def handle_event(self, event):
        pass

    def render(self, screen):
        screen.fill((0, 0, 0))

        # Le soleil (rectangle jaune)
        rect_soleil = pygame.Rect(self.soleil_x - self.soleil_largeur // 2, 0,
                                  self.soleil_largeur, self.game.HEIGHT)
        pygame.draw.rect(screen, (255, 220, 100, 80), rect_soleil)
        pygame.draw.rect(screen, (255, 200, 80), rect_soleil, 2)

        # Le plateau
        rect_plateau = pygame.Rect(self.plateau_x - self.plateau_largeur // 2, 450,
                                   self.plateau_largeur, 25)
        pygame.draw.rect(screen, (100, 80, 60), rect_plateau)
        pygame.draw.rect(screen, (140, 120, 90), rect_plateau, 1)

        # La plante
        ratio = self.sechage / 100
        couleur = (140 - int(40 * ratio), 120 - int(20 * ratio), 90 - int(30 * ratio))
        pygame.draw.ellipse(screen, couleur, (self.plateau_x - 45, 455, 90, 18))

        # Titre
        titre = self.font_title.render(f"Sechage : {self.plante.get('nom')}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(self.game.WIDTH // 2, 30)))

        # Barre de sechage
        barre_x = self.game.WIDTH // 2 - 150
        pygame.draw.rect(screen, (40, 40, 40), (barre_x, 100, 300, 20))
        pygame.draw.rect(screen, (100, 200, 100), (barre_x, 100, 300 * (self.sechage / 100), 20))
        pygame.draw.rect(screen, (180, 160, 140), (barre_x, 100, 300, 20), 1)

        # Barre de chaleur
        pygame.draw.rect(screen, (40, 40, 40), (barre_x, 130, 300, 12))
        if self.chaleur < 80:
            couleur_chaleur = (200, 140, 50)
        else:
            couleur_chaleur = (220, 60, 60)
        pygame.draw.rect(screen, couleur_chaleur, (barre_x, 130, 300 * (self.chaleur / 100), 12))
        pygame.draw.rect(screen, (180, 160, 140), (barre_x, 130, 300, 12), 1)

        # Instruction
        if self.success is None:
            txt = self.font_ui.render("GAUCHE / DROITE pour suivre le soleil", True, (150, 140, 110))
            screen.blit(txt, txt.get_rect(center=(self.game.WIDTH // 2, 530)))

        # Resultat
        if self.success is not None:
            overlay = pygame.Surface((self.game.WIDTH, self.game.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            if self.success:
                msg = "Bravo !"
                couleur = (100, 255, 100)
            else:
                msg = "Rate..."
                couleur = (255, 80, 80)

            resultat = self.font_title.render(msg, True, couleur)
            screen.blit(resultat, resultat.get_rect(center=(self.game.WIDTH // 2, self.game.HEIGHT // 2)))

    def finish(self):
        if self.fini:
            return
        self.fini = True
        if self.on_complete:
            self.on_complete(self.success)