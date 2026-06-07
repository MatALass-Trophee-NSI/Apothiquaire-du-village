#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame
import random
import math


class MinigameTrierState:
    """
MINI JEU ou on tri les bons éléments d'une plante
    """

    def __init__(self, game, previous_state, plante, on_complete):
        self.game = game
        self.previous_state = previous_state
        self.plante = plante
        self.on_complete = on_complete

        # Polices de texte
        self.font_title = pygame.font.Font(None, 36)
        self.font_ui = pygame.font.Font(None, 24)

        # Score et objectif
        self.score = 0
        self.score_objectif = 12
        self.vies = 3
        self.temps_restant = 40.0

        # Elements qui tombent
        self.elements = []
        self.spawn_timer = 0
        self.spawn_interval = 0.7

        # Etat du jeu
        self.resultat = None
        self.result_timer = 0
        self.finished = False

        nom_plante = self.plante.get('nom', 'Feuille')

        # Definition des types d'elements
        self.types_elements = [
            {"type": "bon", "couleur": (100, 200, 100), "label": nom_plante},
            {"type": "mauvais", "couleur": (140, 140, 140), "label": "C"},
            {"type": "mauvais", "couleur": (120, 80, 50), "label": "T"},
            {"type": "mauvais", "couleur": (60, 60, 60), "label": "I"},
        ]

    def _spawn_element(self):
        """
        Fait apparaitre un element en haut de l'ecran.
        Les bons elements apparaissent 60% du temps.
        """
        type_choisi = random.choices(self.types_elements, weights=[60, 15, 15, 10])[0]
        self.elements.append({
            "x": random.randint(80, self.game.WIDTH - 80),
            "y": -50,
            "vitesse": random.uniform(100, 180),
            "donnees": type_choisi,
            "rayon": 30,
        })

    def _dessiner_coeur(self, screen, x, y, taille):
        """Dessine un coeur simple pour representer les vies"""
        r = taille // 2
        pygame.draw.circle(screen, (220, 50, 50), (x - r // 2, y - r // 4), r // 2)
        pygame.draw.circle(screen, (220, 50, 50), (x + r // 2, y - r // 4), r // 2)
        pygame.draw.polygon(screen, (220, 50, 50), [
            (x - r, y - r // 4),
            (x + r, y - r // 4),
            (x, y + r)
        ])

    def handle_event(self, event):
        if self.finished or self.resultat is not None:
            return

        # Clic souris pour attraper les elements
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos_clic = event.pos

            # On parcourt les elements du plus bas vers le plus haut
            for element in sorted(self.elements, key=lambda e: e["y"], reverse=True):
                distance = math.hypot(element["x"] - pos_clic[0], element["y"] - pos_clic[1])

                if distance < element["rayon"]:
                    if element["donnees"]["type"] == "bon":
                        self.score += 1
                    else:
                        self.vies -= 1

                    self.elements.remove(element)
                    break

    def update(self, dt):
        if self.finished:
            return

        if self.resultat is None:
            # Mise a jour du temps
            self.temps_restant -= dt
            self.spawn_timer += dt

            # Apparition des nouveaux elements
            if self.spawn_timer >= self.spawn_interval:
                self._spawn_element()
                self.spawn_timer = 0

            # Deplacement des elements
            for element in self.elements[:]:
                element["y"] += element["vitesse"] * dt

                # Suppression des elements sortis en bas
                if element["y"] > self.game.HEIGHT + 50:
                    self.elements.remove(element)

            # Verification des conditions de fin
            if self.score >= self.score_objectif:
                self.resultat = True
            elif self.vies <= 0 or self.temps_restant <= 0:
                self.resultat = False

        else:
            # Attente avant de quitter
            self.result_timer += dt
            if self.result_timer > 2.0:
                self.finish()

    def render(self, screen):
        screen.fill((0, 0, 0))

        # Titre
        nom_plante = self.plante.get('nom', 'Feuille')
        titre = self.font_title.render(f"Tri : {nom_plante}", True, (220, 200, 150))
        screen.blit(titre, titre.get_rect(center=(self.game.WIDTH // 2, 25)))

        # Barre de progression
        barre_x = 20
        barre_y = 70
        barre_largeur = 250
        barre_hauteur = 20

        pygame.draw.rect(screen, (40, 40, 40), (barre_x, barre_y, barre_largeur, barre_hauteur))
        prog_largeur = (self.score / self.score_objectif) * barre_largeur
        pygame.draw.rect(screen, (100, 200, 100), (barre_x, barre_y, prog_largeur, barre_hauteur))

        # Texte du score
        score_texte = self.font_ui.render(f"{self.score}/{self.score_objectif}", True, (200, 180, 140))
        screen.blit(score_texte, (barre_x + barre_largeur + 10, barre_y + 2))

        # Coeurs (vies)
        taille_coeur = 20
        for i in range(self.vies):
            x_coeur = self.game.WIDTH - 30 - i * (taille_coeur + 5)
            self._dessiner_coeur(screen, x_coeur, 40, taille_coeur)

        # Chronometre
        if self.temps_restant > 5:
            couleur_temps = (200, 180, 140)
        else:
            couleur_temps = (255, 80, 80)

        temps_texte = self.font_ui.render(f"{max(0, int(self.temps_restant))}s", True, couleur_temps)
        screen.blit(temps_texte, temps_texte.get_rect(center=(self.game.WIDTH // 2, 75)))

        # Affichage des elements qui tombent
        for element in self.elements:
            pygame.draw.circle(screen, element["donnees"]["couleur"],
                               (int(element["x"]), int(element["y"])), element["rayon"])
            pygame.draw.circle(screen, (180, 160, 120),
                               (int(element["x"]), int(element["y"])), element["rayon"], 1)

            # Premiere lettre pour identifier
            lettre = self.font_ui.render(element["donnees"]["label"][0], True, (255, 255, 255))
            screen.blit(lettre, lettre.get_rect(center=(element["x"], element["y"])))

        # Affichage du resultat
        if self.resultat is not None:
            overlay = pygame.Surface((self.game.WIDTH, self.game.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            if self.resultat:
                message = "Bravo !"
                couleur = (100, 255, 100)
            else:
                message = "Rate..."
                couleur = (255, 80, 80)

            resultat_texte = self.font_title.render(message, True, couleur)
            screen.blit(resultat_texte, resultat_texte.get_rect(center=(self.game.WIDTH // 2, self.game.HEIGHT // 2)))

    def finish(self):
        if self.finished:
            return
        self.finished = True
        if self.on_complete:
            self.on_complete(self.resultat)