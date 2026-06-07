#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import random
import math


class MinigameEcraserState:
    """
C'est le mini jeu ou on doit écraser les plantes comme le piment par exemple.
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 22)

        # Progression et puissance
        self.total_progress = 0.0
        self.current_power = 50.0
        self.power_direction = 1

        # Zone cible
        self.target_zone = random.uniform(20, 80)
        self.target_width = 15.0

        # Effets visuels
        self.particles = []

        # Etat du jeu
        self.success = None
        self.result_timer = 0
        self.finished = False

    def handle_event(self, event):
        if self.finished:
            return

        # Relachement de la touche pour ecraser
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE and self.success is None:
                self.check_hit()

    def check_hit(self):
        low = self.target_zone - self.target_width / 2
        high = self.target_zone + self.target_width / 2

        # Verification si on a touche la cible
        if low <= self.current_power <= high:
            self.total_progress += 25
            self.target_zone = random.uniform(20, 80)
            self._spawn_particles(True)

            if self.total_progress >= 100:
                self.success = True
        else:
            self._spawn_particles(False)

    def _spawn_particles(self, hit):
        # Effet de poudre qui s'envole
        couleur = (120, 180, 100) if hit else (100, 80, 70)
        for _ in range(6):
            self.particles.append({
                'x': self.game.WIDTH // 2,
                'y': 450,
                'vx': random.uniform(-200, 200),
                'vy': random.uniform(-300, -100),
                'life': 0.5,
                'couleur': couleur
            })

    def update(self, dt):
        if self.finished:
            return

        if self.success is None:
            # La jauge monte et descend comme un pendule
            vitesse = 80 + (self.total_progress * 0.5)
            self.current_power += self.power_direction * vitesse * dt

            # Inversion aux extremites
            if self.current_power >= 100:
                self.current_power = 100
                self.power_direction = -1
            elif self.current_power <= 0:
                self.current_power = 0
                self.power_direction = 1

        else:
            # Attente avant de quitter
            self.result_timer += dt
            if self.result_timer > 2:
                self.finish()

        # Mise a jour des particules
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['vy'] += 1500 * dt
            p['life'] -= dt
            if p['life'] <= 0:
                self.particles.remove(p)

    def render(self, screen):
        screen.fill((0, 0, 0))

        cx = self.game.WIDTH // 2

        # Titre du jeu
        titre = self.font_title.render(f"Ecraser : {self.plante['nom']}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(cx, 30)))

        # Pourcentage de progression
        progression = self.font_title.render(f"{int(self.total_progress)}%", True, (150, 140, 110))
        screen.blit(progression, progression.get_rect(center=(cx, 80)))

        # Instruction
        instruction = self.font_small.render("Appuyez sur ESPACE pour ecraser", True, (150, 140, 110))
        screen.blit(instruction, instruction.get_rect(center=(cx, 120)))

        # Mortier
        pygame.draw.circle(screen, (40, 35, 30), (cx, 450), 90)
        pygame.draw.circle(screen, (25, 20, 15), (cx, 450), 70)

        # Particules de poudre
        for p in self.particles:
            pygame.draw.circle(screen, p['couleur'], (int(p['x']), int(p['y'])), 3)

        # Jauge horizontale
        jauge_x = cx - 150
        jauge_y = 570
        jauge_largeur = 300
        jauge_hauteur = 25

        pygame.draw.rect(screen, (30, 30, 30), (jauge_x, jauge_y, jauge_largeur, jauge_hauteur))

        # Zone cible
        zone_gauche = jauge_x + (self.target_zone - self.target_width / 2) * (jauge_largeur / 100)
        zone_largeur = self.target_width * (jauge_largeur / 100)
        pygame.draw.rect(screen, (80, 100, 60), (zone_gauche, jauge_y, zone_largeur, jauge_hauteur))

        # Curseur de puissance
        puissance_x = jauge_x + (self.current_power / 100) * jauge_largeur
        pygame.draw.line(screen, (220, 180, 100), (puissance_x, jauge_y - 8), (puissance_x, jauge_y + jauge_hauteur + 8), 3)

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