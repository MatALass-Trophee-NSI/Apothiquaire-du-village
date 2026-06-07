#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import os
import sys
from src.utils import get_image_path


class MenuState:
    """
    C'est l'écran d'accueil qui propose
    trois options : Nouvelle partie, Continuer (si sauvegarde existe), et Quitter.
    """

    def __init__(self, game):
        self.game = game
        self.game.music_manager.play_menu_music()

        self.font_button = pygame.font.Font(None, 42)
        self.color_button = (255, 255, 255)
        self.color_selected = (255, 220, 100)

        self.charger_assets()

        # Configuration des boutons
        self.buttons = [
            {"text": "NOUVELLE PARTIE", "action": self.nouvelle_partie, "y": 0},
            {"text": "CONTINUER", "action": self.continuer_partie, "y": 0},
            {"text": "QUITTER", "action": self.quitter_jeu, "y": 0}
        ]

        self.selected_button = 0
        self.hover_button = -1
        self.positionner_boutons()

    def charger_assets(self):
        """
        c'est la méthode qui permet de charger les images du menu

        Le personnage a deux états : yeux ouverts et yeux fermés. et
        On alterne entre les deux pour créer un effet de clignement.
        """
        try:
            bg_path = get_image_path("backgrounds", "interface-accueil1.png")
            self.background = pygame.image.load(bg_path).convert()
            self.background = pygame.transform.scale(
                self.background,
                (self.game.WIDTH, self.game.HEIGHT)
            )

            char_open_path = get_image_path("characters", "apothicaire-femme-mrt-b.png")
            char_closed_path = get_image_path("characters", "apothicaire-femme.png")

            self.character_eyes_open = pygame.image.load(char_open_path).convert_alpha()
            self.character_eyes_closed = pygame.image.load(char_closed_path).convert_alpha()

            # Agrandir le personnage pour qu'il soit bien visible
            scale = 4
            largeur, hauteur = self.character_eyes_open.get_size()
            self.character_eyes_open = pygame.transform.scale(
                self.character_eyes_open,
                (largeur * scale, hauteur * scale)
            )

            largeur_c, hauteur_c = self.character_eyes_closed.get_size()
            self.character_eyes_closed = pygame.transform.scale(
                self.character_eyes_closed,
                (largeur_c * scale, hauteur_c * scale)
            )

            self.current_character = self.character_eyes_open

        except Exception as e:
            # Si les images manquent, créer des rectangles de couleur en secours
            self.background = pygame.Surface((self.game.WIDTH, self.game.HEIGHT))
            self.background.fill((180, 140, 100))

            self.character_eyes_open = pygame.Surface((100, 150))
            self.character_eyes_open.fill((200, 150, 120))
            self.character_eyes_closed = self.character_eyes_open.copy()
            self.current_character = self.character_eyes_open

        # Charger l'asset bouton en bois et le redimensionner
        try:
            bouton_path = get_image_path("ui", "bouton.png")
            bouton_src = pygame.image.load(bouton_path).convert_alpha()
            self.bouton_image = pygame.transform.scale(bouton_src, (300, 70))
        except Exception:
            self.bouton_image = None

    def positionner_boutons(self):
        """
        Les boutons sont alignés verticalement sur la droite de l'écran
        avec un espacement de 100 pixels entre chacun.
        """
        start_y = self.game.HEIGHT // 2 - 50
        espacement = 100

        for i, button in enumerate(self.buttons):
            button["y"] = start_y + i * espacement
            largeur_bouton = 300
            hauteur_bouton = 70
            position_x = self.game.WIDTH - largeur_bouton - 80
            button["rect"] = pygame.Rect(
                position_x,
                button["y"],
                largeur_bouton,
                hauteur_bouton
            )

    def handle_event(self, event):
        """Gère les interactions clavier et souris"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN:
                self.selected_button = (self.selected_button + 1) % len(self.buttons)
            elif event.key == pygame.K_UP:
                self.selected_button = (self.selected_button - 1) % len(self.buttons)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                # Empêcher de continuer s'il n'y a pas de sauvegarde
                if self.selected_button == 1 and not self.game.save_manager.has_save():
                    return
                self.buttons[self.selected_button]["action"]()

        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = pygame.mouse.get_pos()
            self.hover_button = -1
            for i, button in enumerate(self.buttons):
                if button["rect"].collidepoint(mouse_pos):
                    self.hover_button = i
                    self.selected_button = i
                    break

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                for i, button in enumerate(self.buttons):
                    if button["rect"].collidepoint(mouse_pos):
                        # Bloquer "Continuer" si pas de sauvegarde
                        if button["text"] == "CONTINUER" and not self.game.save_manager.has_save():
                            return
                        button["action"]()
                        break

    def update(self, dt):
        """Mise à jour (vide pour le menu statique)"""
        pass

    def render(self, screen):
        """Affiche le menu"""
        screen.blit(self.background, (0, 0))

        # Overlay sombre sur la droite pour mieux voir les boutons
        overlay = pygame.Surface((450, self.game.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (self.game.WIDTH - 450, 0))

        # Dessiner les trois boutons
        for i, button in enumerate(self.buttons):
            self.dessiner_bouton(screen, button, i)

        # Message "Aucune sauvegarde" sous le bouton Continuer
        if not self.game.save_manager.has_save():
            no_save = pygame.font.Font(None, 20).render(
                "(Aucune sauvegarde)",
                True,
                (150, 150, 150)
            )
            no_save_rect = no_save.get_rect(
                centerx=self.buttons[1]["rect"].centerx,
                top=self.buttons[1]["rect"].bottom + 5
            )
            screen.blit(no_save, no_save_rect)

    def dessiner_bouton(self, screen, button, index):
        """
        Dessine un bouton avec effet visuel selon son état

        Un bouton peut être : sélectionné, survolé, désactivé ou normal.
        Le bouton "Continuer" est grisé s'il n'y a pas de sauvegarde.
        """
        est_selectionne = index == self.selected_button
        est_survole = index == self.hover_button
        rect = button["rect"]
        est_desactive = (
                button["text"] == "CONTINUER" and
                not self.game.save_manager.has_save()
        )

        if self.bouton_image:
            # Copie teintée selon l'état du bouton
            image = self.bouton_image.copy()

            if est_desactive:
                # Teinte sombre pour indiquer l'indisponibilité
                teinte = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                teinte.fill((0, 0, 0, 120))
                image.blit(teinte, (0, 0))
            elif est_selectionne or est_survole:
                # Teinte dorée pour indiquer la sélection
                teinte = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                teinte.fill((255, 200, 0, 80))
                image.blit(teinte, (0, 0))

            screen.blit(image, rect.topleft)

        # Texte du bouton
        if est_desactive:
            couleur_texte = (120, 100, 90)
        elif est_selectionne or est_survole:
            couleur_texte = self.color_selected
        else:
            couleur_texte = self.color_button

        text = self.font_button.render(button["text"], True, couleur_texte)
        text_rect = text.get_rect(center=rect.center)
        screen.blit(text, text_rect)

    def nouvelle_partie(self):
        """
        Lance une nouvelle partie

        Réinitialise les gestionnaires et supprime toute sauvegarde existante
        pour repartir de zéro (jour 1, 0 pièces, 0 patients traités).
        """
        self.game.patient_manager.reset()
        self.game.day_manager.reset()

        if self.game.save_manager.has_save():
            self.game.save_manager.delete_save()

        from src.states.character_select import CharacterSelectState
        self.game.change_state(CharacterSelectState(self.game))

    def continuer_partie(self):
        """
        Le bouton qui permet charger la sauvegarde existante si elle existe.
        """
        if not self.game.save_manager.has_save():
            return

        save_data = self.game.save_manager.load_game(self.game)

        if save_data:
            from src.states.apothicaire import ApothicaireState
            apothicaire = ApothicaireState(self.game)

            # Restaurer les données sauvegardées
            apothicaire.jour = save_data.get("jour", 1)
            apothicaire.reputation = save_data.get("reputation", 50)
            apothicaire.argent = save_data.get("argent", 0)
            apothicaire.argent_debut_jour = save_data.get("argent", 0)

            self.game.change_state(apothicaire)

    def quitter_jeu(self):
        """Bouton qui permet de fermer le jeu """
        self.game.running = False