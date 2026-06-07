#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import math


class MinigameMelangeState:
    """
    Mini-jeu : Melanger les deux plantes en maintenant la touche espace.
    Il faut maintenir la cuillere qui tourne pour melanger jusqu'a ce que la barre soit pleine.
    """

    def __init__(self, game, previous_state, plante1, plante2, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante1 = plante1
        self.plante2 = plante2
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_text = pygame.font.Font(None, 24)

        # La vitesse de rotation de la cuillere
        self.vitesse_rotation = 0
        self.angle = 0

        # Les frottements et l'acceleration
        self.friction = 0.96
        self.acceleration = 180

        # La progression du melange
        self.progress = 0
        self.temps_requis = 5.0

        # Etat du jeu
        self.success = None
        self.result_timer = 0
        self.finished = False

    def handle_event(self, event):
        if self.finished:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and self.success is not None:
                self.finish()

    def update(self, dt):
        if self.finished:
            return

        if self.success is None:
            touches = pygame.key.get_pressed()

            # Si on maintient espace, on accelere et on progresse
            if touches[pygame.K_SPACE]:
                self.vitesse_rotation += self.acceleration * dt

                # On progresse seulement si on tourne assez vite
                if self.vitesse_rotation > 20:
                    self.progress += dt
            else:
                # Sinon, la vitesse diminue
                self.vitesse_rotation *= self.friction

            # On limite la vitesse
            self.vitesse_rotation = max(0, min(250, self.vitesse_rotation))
            self.angle += self.vitesse_rotation * dt

            # Victoire si on a assez melange
            if self.progress >= self.temps_requis:
                self.success = True

        else:
            # On attend avant de quitter
            self.result_timer += dt
            if self.result_timer > 2.0:
                self.finish()

    def render(self, screen):
        screen.fill((0, 0, 0))

        cx = self.game.WIDTH // 2
        cy = 350

        # Titre
        titre = self.font_title.render("Melange des plantes", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(self.game.WIDTH // 2, 30)))

        # Le bol
        pygame.draw.circle(screen, (55, 45, 40), (cx, cy), 150)
        pygame.draw.circle(screen, (40, 35, 30), (cx, cy), 140)

        # Le liquide
        pygame.draw.circle(screen, (100, 140, 180), (cx, cy), 135)

        # La cuillere
        angle_rad = math.radians(self.angle)
        bout_x = cx + 130 * math.cos(angle_rad)
        bout_y = cy + 130 * math.sin(angle_rad)

        pygame.draw.line(screen, (100, 80, 60), (cx, cy), (bout_x, bout_y), 6)
        pygame.draw.circle(screen, (130, 110, 90), (int(bout_x), int(bout_y)), 10)

        # Barre de progression
        barre_x = self.game.WIDTH // 2 - 150
        barre_y = 550
        barre_largeur = 300
        barre_hauteur = 12

        pygame.draw.rect(screen, (40, 40, 40), (barre_x, barre_y, barre_largeur, barre_hauteur))
        progression = (self.progress / self.temps_requis) * barre_largeur
        pygame.draw.rect(screen, (100, 180, 200), (barre_x, barre_y, progression, barre_hauteur))

        # Instruction
        if self.success is None:
            instruction = self.font_text.render("MAINTENEZ ESPACE pour melanger", True, (150, 140, 110))
            screen.blit(instruction, instruction.get_rect(center=(self.game.WIDTH // 2, 600)))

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
        else:
            self.game.change_state(self.previous_state)