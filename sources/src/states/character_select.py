#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import os
from src.utils import get_image_path, get_asset_path


class CharacterSelectState:
    """
    C'est l'écran de sélection du personnage

    Le joueur choisit entre l'apothicaire homme ou femme.
    Le sprite choisi sera utilisé dans tout le jeu.
    """

    def __init__(self, game):
        self.game = game

        self.font_title = pygame.font.Font(None, 64)
        self.font_text = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)

        self.selected = 0  # 0 = femme, 1 = homme

        self.charger_sprites()
        self.charger_son()

        # Palette de couleurs
        self.color_bg = (240, 230, 215)
        self.color_text = (50, 50, 50)
        self.color_selected = (255, 215, 0)

    def charger_sprites(self):
        """
        Charge les sprites des deux personnages jouables.
        """
        try:
            femme_path = get_image_path("characters", "apothicaire-femme.png")
            homme_path = get_image_path("characters", "apothicaire-homme1.png")

            self.sprite_femme = pygame.image.load(femme_path).convert_alpha()
            self.sprite_homme = pygame.image.load(homme_path).convert_alpha()

            scale = 5
            largeur_f, hauteur_f = self.sprite_femme.get_size()
            largeur_h, hauteur_h = self.sprite_homme.get_size()

            self.sprite_femme = pygame.transform.scale(
                self.sprite_femme,
                (largeur_f * scale, hauteur_f * scale)
            )
            self.sprite_homme = pygame.transform.scale(
                self.sprite_homme,
                (largeur_h * scale, hauteur_h * scale)
            )

        except Exception:
            # Rectangles de secours si les images manquent
            self.sprite_femme = pygame.Surface((100, 150))
            self.sprite_femme.fill((200, 100, 150))
            self.sprite_homme = pygame.Surface((100, 150))
            self.sprite_homme.fill((100, 150, 200))

    def charger_son(self):
        """
        Charge le son sfx de sélection

        """
        try:
            sound_path = get_asset_path("audio", "sfx",
                                        "emilianodleon-select-button-ui-395763.mp3")
            self.select_sound = pygame.mixer.Sound(sound_path)
            self.select_sound.set_volume(0.5)
        except Exception:
            self.select_sound = None

    def handle_event(self, event):
        """Gère les interactions clavier et souris"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                if self.selected != 0:
                    self.selected = 0
                    self.jouer_son_selection()

            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                if self.selected != 1:
                    self.selected = 1
                    self.jouer_son_selection()

            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.jouer_son_selection()
                self.confirmer_selection()

            elif event.key == pygame.K_ESCAPE:
                # Retour au menu
                from src.states.menu import MenuState
                self.game.change_state(MenuState(self.game))

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            femme_rect = self.obtenir_rect_personnage(0)
            homme_rect = self.obtenir_rect_personnage(1)

            if femme_rect.collidepoint(mouse_pos):
                self.selected = 0
                self.jouer_son_selection()
                self.confirmer_selection()
            elif homme_rect.collidepoint(mouse_pos):
                self.selected = 1
                self.jouer_son_selection()
                self.confirmer_selection()

        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = pygame.mouse.get_pos()
            femme_rect = self.obtenir_rect_personnage(0)
            homme_rect = self.obtenir_rect_personnage(1)

            ancien_selected = self.selected

            if femme_rect.collidepoint(mouse_pos):
                self.selected = 0
            elif homme_rect.collidepoint(mouse_pos):
                self.selected = 1

            # Jouer le son seulement si la sélection a changé
            if ancien_selected != self.selected:
                self.jouer_son_selection()

    def jouer_son_selection(self):
        """Joue le son de sélection"""
        if self.select_sound:
            self.select_sound.play()

    def obtenir_rect_personnage(self, index):
        centre_y = self.game.HEIGHT // 2
        largeur_carte = 250
        hauteur_carte = 350

        if index == 0:
            x = self.game.WIDTH // 4 - largeur_carte // 2
        else:
            x = 3 * self.game.WIDTH // 4 - largeur_carte // 2

        return pygame.Rect(x, centre_y - hauteur_carte // 2,
                           largeur_carte, hauteur_carte)

    def confirmer_selection(self):
        """
        Enregistre le choix du joueur et passe au prologue

        Le sprite choisi sera utilisé pour tout le jeu.
        """
        if self.selected == 0:
            self.game.player_gender = "femme"
            self.game.player_sprite = self.sprite_femme
        else:
            self.game.player_gender = "homme"
            self.game.player_sprite = self.sprite_homme

        # Transition musicale douce vers le prologue
        self.game.music_manager.fade_out(1000)

        from src.states.prologue import PrologueState
        self.game.change_state(PrologueState(self.game))

    def update(self, dt):
        """Mise à jour
        TODO: Implémenter des animations"""
        pass

    def render(self, screen):
        """Affiche l'écran de sélection"""
        screen.fill(self.color_bg)

        titre = self.font_title.render("Choisissez votre personnage", True, self.color_text)
        titre_rect = titre.get_rect(center=(self.game.WIDTH // 2, 80))
        screen.blit(titre, titre_rect)

        # Carte de gauche (femme)
        femme_x = self.game.WIDTH // 4
        self.afficher_personnage(screen, 0, femme_x, self.sprite_femme)

        # Carte de droite (homme)
        homme_x = 3 * self.game.WIDTH // 4
        self.afficher_personnage(screen, 1, homme_x, self.sprite_homme)

    def afficher_personnage(self, screen, index, centre_x, sprite):
        """
        Affiche le sprite.
        """
        centre_y = self.game.HEIGHT // 2
        est_selectionne = index == self.selected

        if est_selectionne:
            lueur = sprite.copy()
            lueur.fill((255, 215, 0, 90), special_flags=pygame.BLEND_RGBA_MULT)
            lueur.set_alpha(180)
            for dx, dy in [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, -5), (0, 5), (-5, 0), (5, 0)]:
                screen.blit(lueur, sprite.get_rect(center=(centre_x + dx, centre_y + dy)))

        screen.blit(sprite, sprite.get_rect(center=(centre_x, centre_y)))