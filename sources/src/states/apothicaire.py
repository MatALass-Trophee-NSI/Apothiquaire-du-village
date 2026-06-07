#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import math
import os
from src.utils import get_image_path


class ApothicaireState:
    """
    Echoppe de l'apothicaire
    """

    def __init__(self, game):
        self.game = game

        self.police_petite       = pygame.font.Font(None, 24)
        self.police_notification = pygame.font.Font(None, 28)
        self.police_volume       = pygame.font.Font(None, 20)

        self.jour_actuel          = game.day_manager.jour_actuel
        self.reputation           = 50
        self.pieces               = 0
        self.pieces_debut_journee = 0

        self.temps_ecoule       = 0
        self.pulse_notification = 0

        self.largeur       = game.WIDTH
        self.hauteur       = game.HEIGHT
        self.zone_survolee = None

        # Frontière verticale entre le fond de l'échoppe et le comptoir.
        # Tout ce qui est au-dessus est le décor mural, tout en dessous est le comptoir.
        self.position_comptoir_y = self.hauteur - 420

        self.panneau_volume_visible = False

        self.charger_fond()
        self.charger_personnage()
        self.charger_comptoir()
        self.charger_grimoire()
        self.initialiser_zones_cliquables()

    def charger_fond(self):
        """
        Charge l'image de fond
        """
        try:
            chemin = get_image_path("backgrounds", "scene-apothicaire.png")
            if os.path.exists(chemin):
                self.sprite_fond = pygame.image.load(chemin).convert()
                self.sprite_fond = pygame.transform.scale(self.sprite_fond, (self.largeur, self.hauteur))
            else:
                self.sprite_fond = None
        except Exception:
            self.sprite_fond = None

    def charger_personnage(self):
        """
        Charge le sprite du personnage sélectionné dans l'écran de choix.
        """
        try:
            if hasattr(self.game, 'player_sprite') and self.game.player_sprite:
                self.sprite_personnage = self.game.player_sprite
            else:
                chemin = get_image_path("characters", "apothicaire-femme.png")
                if os.path.exists(chemin):
                    sprite_brut = pygame.image.load(chemin).convert_alpha()
                    facteur_echelle = 7
                    larg, haut = sprite_brut.get_size()
                    self.sprite_personnage = pygame.transform.scale(
                        sprite_brut, (int(larg * facteur_echelle), int(haut * facteur_echelle))
                    )
                else:
                    self.sprite_personnage = None
        except Exception:
            self.sprite_personnage = None

    def charger_comptoir(self):
        """
        Charge l'image du comptoir
        """
        chemin = get_image_path("backgrounds", "comptoir.png")
        self._comptoir_brut = pygame.image.load(chemin).convert_alpha()
        self._rescaler_comptoir(self.largeur)

    def _rescaler_comptoir(self, largeur_ecran):
        """
        Redimensionne le sprite du comptoir pour remplir exactement l'espace bas de l'écran.
        """
        hauteur_zone = self.hauteur - self.position_comptoir_y
        self.sprite_comptoir = pygame.transform.scale(self._comptoir_brut, (largeur_ecran, hauteur_zone))

    def charger_grimoire(self):
        """
        Charge le grimoire posé sur le comptoir — l'objet interactif central de l'échoppe.
        """
        try:
            chemin = get_image_path("ui", "livre-sur-table.png")
            if os.path.exists(chemin):
                sprite_brut = pygame.image.load(chemin).convert_alpha()
                facteur_echelle = 2.2
                larg, haut = sprite_brut.get_size()
                self.sprite_grimoire = pygame.transform.scale(
                    sprite_brut, (int(larg * facteur_echelle), int(haut * facteur_echelle))
                )
            else:
                self.sprite_grimoire = None
        except Exception:
            self.sprite_grimoire = None

    def initialiser_zones_cliquables(self):
        # Le rect réel du grimoire est recalculé à chaque frame dans afficher_grimoire().
        # On initialise ici avec un placeholder pour éviter les KeyError au démarrage.
        self.zones_cliquables = {"grimoire": pygame.Rect(0, 0, 100, 100)}


    def patient_en_attente(self):
        """
        Retourne True tant qu'il reste au moins un patient non traité aujourd'hui.
        """
        prochain = self.game.patient_manager.get_next_patient_for_day(
            self.game.day_manager.jour_actuel,
            self.game.day_manager.patients_traites_aujourd_hui
        )
        return prochain is not None

    def verifier_fin_journee(self):
        """
        Charge les évenements de fin de journée
        """
        if not self.patient_en_attente():
            jour_en_cours  = self.game.day_manager.jour_actuel
            jours_a_venir  = False

            for jour in range(jour_en_cours + 1, jour_en_cours + 20):
                if self.game.patient_manager.count_patients_for_day(jour) > 0:
                    jours_a_venir = True
                    break

            if not jours_a_venir:
                self.game.save_manager.save_game(self.game)
                from src.states.ending_state import EndingState
                self.game.change_state(EndingState(self.game, self.pieces))
            else:
                pieces_du_jour  = self.pieces - self.pieces_debut_journee
                jour_termine    = self.game.day_manager.jour_actuel
                self.game.day_manager.nouveau_jour()
                jour_suivant    = self.game.day_manager.jour_actuel

                self.game.save_manager.save_game(self.game)

                from src.states.day_transition import DayTransitionState
                self.game.change_state(DayTransitionState(
                    self.game, self, jour_termine, jour_suivant, pieces_du_jour
                ))

                self.jour_actuel          = jour_suivant
                self.pieces_debut_journee = self.pieces

    def check_end_of_day(self):
        self.verifier_fin_journee()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.save_manager.save_game(self.game)
                from src.states.menu import MenuState
                self.game.change_state(MenuState(self.game))

            elif event.key == pygame.K_SPACE:
                if self.patient_en_attente():
                    self.accueillir_patient()

            elif event.key == pygame.K_g:
                self.ouvrir_grimoire()

            elif event.key == pygame.K_v:
                self.panneau_volume_visible = not self.panneau_volume_visible


            elif self.panneau_volume_visible:
                gestionnaire = self.game.music_manager
                if event.key in (pygame.K_KP_PLUS, pygame.K_EQUALS):
                    gestionnaire.augmenter_musique()
                elif event.key in (pygame.K_KP_MINUS, pygame.K_MINUS):
                    gestionnaire.diminuer_musique()
                elif event.key == pygame.K_LEFTBRACKET:
                    gestionnaire.diminuer_sfx()
                elif event.key == pygame.K_RIGHTBRACKET:
                    gestionnaire.augmenter_sfx()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            position_souris = pygame.mouse.get_pos()


            if self.panneau_volume_visible:
                if self._gerer_clic_volume(position_souris):
                    return

            if self.zones_cliquables["grimoire"].collidepoint(position_souris):
                self.ouvrir_grimoire()
            elif self.patient_en_attente():
                self.accueillir_patient()

        elif event.type == pygame.MOUSEMOTION:
            position_souris = pygame.mouse.get_pos()
            self.zone_survolee = None
            for nom_zone, rect_zone in self.zones_cliquables.items():
                if rect_zone.collidepoint(position_souris):
                    self.zone_survolee = nom_zone
                    break

    def _gerer_clic_volume(self, position_souris):
        """
        Intercepte les clics sur les boutons +/- avant qu'ils ne déclenchent
        une action de jeu (accueil patient, grimoire, etc.).
        Retourne True si le clic appartient au panneau et a été traité.
        """
        gestionnaire = self.game.music_manager
        boutons = self._calculer_rects_boutons_volume()

        if boutons["musique_moins"].collidepoint(position_souris):
            gestionnaire.diminuer_musique()
            return True
        if boutons["musique_plus"].collidepoint(position_souris):
            gestionnaire.augmenter_musique()
            return True
        if boutons["sfx_moins"].collidepoint(position_souris):
            gestionnaire.diminuer_sfx()
            return True
        if boutons["sfx_plus"].collidepoint(position_souris):
            gestionnaire.augmenter_sfx()
            return True
        return False

    def _calculer_rects_boutons_volume(self):
        """
        Source unique des coordonnées des boutons du panneau volume.
        Partagée entre la détection de clic et le dessin pour garantir la cohérence.
        """
        px, py        = 20, 60
        taille_bouton = 22

        return {
            "musique_moins": pygame.Rect(px + 10,  py + 38, taille_bouton, taille_bouton),
            "musique_plus":  pygame.Rect(px + 155, py + 38, taille_bouton, taille_bouton),
            "sfx_moins":     pygame.Rect(px + 10,  py + 75, taille_bouton, taille_bouton),
            "sfx_plus":      pygame.Rect(px + 155, py + 75, taille_bouton, taille_bouton),
        }

    # ------------------------------------------------------------------
    # Mise à jour
    # ------------------------------------------------------------------

    def update(self, dt):
        """
        Avance les animations à chaque frame.
        La respiration et la pulsation de la notification sont pilotées par dt
        pour rester fluides quel que soit le framerate.
        """
        self.temps_ecoule += dt

        if self.patient_en_attente():
            self.pulse_notification += dt * 2

        self.game.music_manager.play_game_music()

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------

    def render(self, screen):
        if self.sprite_fond:
            screen.blit(self.sprite_fond, (0, 0))
        else:
            screen.fill((120, 80, 60))

        self.afficher_hud(screen)
        self.afficher_personnage(screen)
        self.afficher_comptoir(screen)
        self.afficher_grimoire(screen)

        if self.patient_en_attente():
            self.afficher_notification_patient(screen)
        else:
            self.afficher_message_fin_journee(screen)

        self.afficher_instructions(screen)

        if self.panneau_volume_visible:
            self.afficher_panneau_volume(screen)

    def afficher_hud(self, screen):
        """Bandeau fixe en haut : jour en cours, argent accumulé, avancement des patients."""
        couleur = (255, 230, 150)
        screen.blit(self.police_petite.render(f"Jour {self.jour_actuel}", True, couleur), (20, 15))
        screen.blit(self.police_petite.render(f"Argent: {self.pieces} pieces", True, couleur), (300, 15))

        total_jour       = self.game.patient_manager.count_patients_for_day(self.jour_actuel)
        patients_traites = len(self.game.day_manager.patients_traites_aujourd_hui)
        screen.blit(
            self.police_petite.render(f"Patients: {patients_traites}/{total_jour}", True, couleur),
            (600, 15)
        )

    def afficher_personnage(self, screen):
        """
        Positionne le personnage de façon à ce que le comptoir cache ses jambes.
        L'ancrage +280 sous position_comptoir_y fait dépasser le buste au-dessus du bois.
        La sinusoïde crée une légère respiration continue.
        """
        if not self.sprite_personnage:
            return

        centre_x           = self.largeur // 2
        offset_respiration = int(math.sin(self.temps_ecoule * 1.5) * 2)
        larg_sprite, haut_sprite = self.sprite_personnage.get_size()
        pos_x = centre_x - larg_sprite // 2
        pos_y = self.position_comptoir_y + 280 - haut_sprite + offset_respiration
        screen.blit(self.sprite_personnage, (pos_x, pos_y))

    def afficher_comptoir(self, screen):
        """
        Rescale le comptoir si la taille de la fenêtre a changé depuis la dernière frame,
        puis l'affiche pour qu'il couvre exactement tout l'espace sous position_comptoir_y.
        """
        larg_ecran    = screen.get_width()
        haut_ecran    = screen.get_height()
        haut_attendue = haut_ecran - self.position_comptoir_y

        if (self.sprite_comptoir.get_width()  != larg_ecran or
                self.sprite_comptoir.get_height() != haut_attendue):
            self.sprite_comptoir = pygame.transform.scale(
                self._comptoir_brut, (larg_ecran, haut_attendue)
            )

        screen.blit(self.sprite_comptoir, (0, self.position_comptoir_y))

    def afficher_grimoire(self, screen):
        """
        Pose le grimoire sur la surface en bois du comptoir.
        Le ratio 0.50 correspond à la hauteur de la planche dans l'image comptoir.png —
        à ajuster si le sprite du comptoir est remplacé.
        L'effet de lueur au survol indique que l'objet est cliquable.
        """
        if not self.sprite_grimoire:
            return

        rect_grimoire = self.sprite_grimoire.get_rect()
        rect_grimoire.centerx = screen.get_width() // 2 - 220

        hauteur_comptoir = screen.get_height() - self.position_comptoir_y
        y_surface_bois   = self.position_comptoir_y + int(hauteur_comptoir * 0.50)
        rect_grimoire.bottom = y_surface_bois

        if self.zone_survolee == "grimoire":
            lueur = self.sprite_grimoire.copy()
            lueur.set_alpha(180)
            for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
                screen.blit(lueur, (rect_grimoire.x + dx, rect_grimoire.y + dy))

        screen.blit(self.sprite_grimoire, rect_grimoire)
        self.zones_cliquables["grimoire"] = rect_grimoire

    def afficher_notification_patient(self, screen):
        """
        Texte pulsant indiquant qu'un patient frappe à la porte.
        L'opacité oscille via une sinusoïde pour attirer l'oeil sans être agressif.
        """
        y_notif = self.hauteur - 90
        alpha   = int(210 + 45 * abs(math.sin(self.pulse_notification)))

        texte = self.police_notification.render("! Un patient cogne a la porte !", True, (255, 255, 255))
        texte.set_alpha(alpha)
        screen.blit(texte, texte.get_rect(center=(self.largeur // 2, y_notif + 18)))

    def afficher_message_fin_journee(self, screen):
        """Message discret indiquant la fin de journée avant la transition automatique."""
        y       = self.hauteur - 90
        message = self.police_petite.render(
            "Plus de patients aujourd'hui - Fin du jour automatique...",
            True, (120, 100, 80)
        )
        screen.blit(message, message.get_rect(center=(self.largeur // 2, y)))

    def afficher_instructions(self, screen):
        """Rappel des raccourcis claviers, positionné juste sous la notification."""
        y            = self.hauteur - 90 + 55 + 8
        instructions = self.police_petite.render(
            "[G] Grimoire   |   [ESPACE] Patient   |   [V] Volume   |   [ESC] Menu",
            True, (160, 140, 120)
        )
        screen.blit(instructions, instructions.get_rect(center=(self.largeur // 2, y)))

    def afficher_panneau_volume(self, screen):
        """
        Panneau semi-transparent affiché en haut à gauche quand [V] est pressé.
        Deux lignes : musique d'ambiance et effets sonores, chacune avec une barre visuelle.
        """
        gestionnaire    = self.game.music_manager
        px, py          = 20, 60
        largeur_panneau = 200
        hauteur_panneau = 110

        fond = pygame.Surface((largeur_panneau, hauteur_panneau), pygame.SRCALPHA)
        fond.fill((30, 20, 10, 210))
        screen.blit(fond, (px, py))
        pygame.draw.rect(screen, (160, 120, 60), (px, py, largeur_panneau, hauteur_panneau), 2, border_radius=4)

        titre = self.police_volume.render("Volume", True, (220, 190, 130))
        screen.blit(titre, (px + largeur_panneau // 2 - titre.get_width() // 2, py + 8))

        boutons = self._calculer_rects_boutons_volume()
        self._dessiner_ligne_volume(screen, px, py + 30,
            "Musique", gestionnaire.volume_musique,
            boutons["musique_moins"], boutons["musique_plus"])
        self._dessiner_ligne_volume(screen, px, py + 67,
            "SFX", gestionnaire.volume_sfx,
            boutons["sfx_moins"], boutons["sfx_plus"])

    def _dessiner_ligne_volume(self, screen, x, y, label, valeur, rect_moins, rect_plus):
        """
        Une ligne de contrôle de volume : label à gauche, boutons - / + aux extrémités,
        barre de progression proportionnelle à la valeur (0.0 → 1.0) au centre.
        """
        couleur_texte      = (200, 180, 140)
        couleur_fond_barre = (70, 55, 35)
        couleur_barre      = (120, 200, 100)
        couleur_bouton     = (80, 60, 35)
        couleur_bordure    = (160, 120, 60)

        label_surf = self.police_volume.render(label, True, couleur_texte)
        screen.blit(label_surf, (x + 10, y))

        pygame.draw.rect(screen, couleur_bouton, rect_moins, border_radius=3)
        pygame.draw.rect(screen, couleur_bordure, rect_moins, 1, border_radius=3)
        screen.blit(
            self.police_volume.render("-", True, (255, 255, 255)),
            self.police_volume.render("-", True, (255, 255, 255)).get_rect(center=rect_moins.center)
        )

        barre_x       = rect_moins.right + 4
        barre_y       = rect_moins.y + 5
        barre_largeur = rect_plus.left - rect_moins.right - 8
        barre_hauteur = 12

        pygame.draw.rect(screen, couleur_fond_barre,
                         (barre_x, barre_y, barre_largeur, barre_hauteur), border_radius=3)
        largeur_remplie = int(barre_largeur * valeur)
        if largeur_remplie > 0:
            pygame.draw.rect(screen, couleur_barre,
                             (barre_x, barre_y, largeur_remplie, barre_hauteur), border_radius=3)

        pct_surf = self.police_volume.render(f"{int(valeur * 100)}%", True, couleur_texte)
        screen.blit(pct_surf, (barre_x + barre_largeur // 2 - pct_surf.get_width() // 2, barre_y - 1))

        pygame.draw.rect(screen, couleur_bouton, rect_plus, border_radius=3)
        pygame.draw.rect(screen, couleur_bordure, rect_plus, 1, border_radius=3)
        screen.blit(
            self.police_volume.render("+", True, (255, 255, 255)),
            self.police_volume.render("+", True, (255, 255, 255)).get_rect(center=rect_plus.center)
        )

    # ------------------------------------------------------------------
    # Navigation vers d'autres états
    # ------------------------------------------------------------------

    def accueillir_patient(self):
        """
        Récupère le prochain patient de la file et bascule vers l'écran de consultation.
        La sauvegarde avant transition garantit qu'aucune progression n'est perdue.
        """
        prochain_patient = self.game.patient_manager.get_next_patient_for_day(
            self.game.day_manager.jour_actuel,
            self.game.day_manager.patients_traites_aujourd_hui
        )
        if prochain_patient:
            self.game.save_manager.save_game(self.game)
            from src.states.client import ClientState
            self.game.change_state(ClientState(self.game, self, prochain_patient))

    def ouvrir_grimoire(self):
        """
        Ouvre le grimoire en mode libre (sans patient associé).
        """
        from src.states.grimoire import GrimoireState
        self.game.change_state(GrimoireState(self.game, self, patient=None))