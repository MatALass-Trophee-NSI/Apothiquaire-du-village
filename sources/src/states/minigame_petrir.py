#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import math


class MinigamePetrirState:
    """
Le mini jeu ou on pétrit des plantes comme le Hénné
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_ui = pygame.font.Font(None, 22)

        # Niveau d'effort actuel
        self.effort_level = 0.0

        # Progression du petrissage
        self.progress = 0.0
        self.target_progress = 100.0

        # Vitesse de descente de l'effort et de la progression
        self.effort_decay = 5.0
        self.decay_rate = 15.0

        # Zone ideale d'effort
        self.ideal_zone_min = 40
        self.ideal_zone_max = 80

        # Pour forcer l'alternance des touches
        self.last_key = None

        # Etat du jeu
        self.success = None
        self.result_timer = 0
        self.finished = False

    def handle_event(self, event):
        if self.finished or self.success is not None:
            return

        if event.type == pygame.KEYDOWN:
            # On alterne gauche et droite pour simuler les deux mains
            if event.key == pygame.K_LEFT and self.last_key != pygame.K_LEFT:
                self.effort_level += 8.0
                self.last_key = pygame.K_LEFT

            elif event.key == pygame.K_RIGHT and self.last_key != pygame.K_RIGHT:
                self.effort_level += 8.0
                self.last_key = pygame.K_RIGHT

    def update(self, dt):
        if self.finished:
            return

        if self.success is None:
            # L'effort redescend naturellement
            self.effort_level = max(0, self.effort_level - self.effort_decay * dt * 10)

            # Calcul de la progression selon la zone
            if self.ideal_zone_min <= self.effort_level <= self.ideal_zone_max:
                # Dans la zone ideale : progression rapide
                self.progress += dt * 20

            elif self.effort_level > self.ideal_zone_max:
                # Trop rapide : progression lente
                self.progress += dt * 5

            else:
                # Trop lent : la pate durcit
                self.progress = max(0, self.progress - self.decay_rate * dt)

            # Verification de la victoire
            if self.progress >= self.target_progress:
                self.success = True

        else:
            # Attente avant de quitter
            self.result_timer += dt
            if self.result_timer > 2.0:
                self.finish()

    def render(self, screen):
        screen.fill((0, 0, 0))

        cx = self.game.WIDTH // 2

        # Titre du jeu
        titre = self.font_title.render(f"Petrissage : {self.plante.get('nom')}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(cx, 30)))

        # Instruction
        instruction = self.font_ui.render("ALTERNEZ GAUCHE et DROITE", True, (150, 140, 110))
        screen.blit(instruction, instruction.get_rect(center=(cx, 70)))

        # Jauge d'effort
        barre_x = cx - 150
        barre_y = 200
        barre_largeur = 300
        barre_hauteur = 25

        pygame.draw.rect(screen, (40, 40, 40), (barre_x, barre_y, barre_largeur, barre_hauteur))

        # Zone ideale (verte)
        zone_gauche = barre_x + (self.ideal_zone_min / 100) * barre_largeur
        zone_largeur = (self.ideal_zone_max - self.ideal_zone_min) / 100 * barre_largeur
        pygame.draw.rect(screen, (60, 120, 60), (zone_gauche, barre_y, zone_largeur, barre_hauteur))

        # Curseur d'effort actuel
        effort_largeur = min(barre_largeur, (self.effort_level / 100) * barre_largeur)

        if self.ideal_zone_min <= self.effort_level <= self.ideal_zone_max:
            couleur_curseur = (100, 255, 100)
        elif self.effort_level > self.ideal_zone_max:
            couleur_curseur = (255, 80, 80)
        else:
            couleur_curseur = (200, 200, 200)

        pygame.draw.rect(screen, couleur_curseur, (barre_x, barre_y, effort_largeur, barre_hauteur))
        pygame.draw.rect(screen, (180, 160, 140), (barre_x, barre_y, barre_largeur, barre_hauteur), 1)

        # Barre de progression
        prog_largeur = (self.progress / self.target_progress) * 300
        pygame.draw.rect(screen, (40, 40, 40), (barre_x, 250, 300, 10))
        pygame.draw.rect(screen, (100, 180, 255), (barre_x, 250, prog_largeur, 10))

        # TODO: Representer la boule de pate qui s'ecrase et s'etire selon l'effort
        # La forme pourrait s'elargir quand on appuie sur les touches
        # et revenir a une forme ronde quand l'effort est faible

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