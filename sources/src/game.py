import pygame
import sys
import os
from src.states.menu import MenuState
from src.systems.patient_manager import PatientManager
from src.systems.save_manager import SaveManager
from src.systems.music_manager import MusicManager
from src.systems.day_manager import DayManager


class Game:
    """
    C'est la classee principale du jeu.
    C'est ici qu'on gere  la boucle de jeu, les transitions d'états et les gestionnaires centralisés.
    Ainsi que le transitions entre les différentes scenes.
    """

    def __init__(self):
        #Nous initialisons le mixer en premier pour éviter les latances
        pygame.mixer.pre_init(44100, -16, 2, 2048)
        pygame.init()

        self._initialiser_affichage()
        self._initialiser_gestionnaires()

        self.clock = pygame.time.Clock()
        self.running = True
        self.current_state = MenuState(self)

        # Définis lors de la sélection de personnage
        self.player_gender = None
        self.player_sprite = None

    def _initialiser_affichage(self):
        """
        Lance le jeu en fenêtré fixe 1280x720.
        """
        self.DESIGN_WIDTH = 1280
        self.DESIGN_HEIGHT = 720
        self.FPS = 60

        self.WIDTH = self.DESIGN_WIDTH
        self.HEIGHT = self.DESIGN_HEIGHT

        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("L'Apothicaire du Village")

        self.scale_x = 1.0
        self.scale_y = 1.0

    def _initialiser_gestionnaires(self):
        """
        Initialise les quatre gestionnaires centraux du jeu.
        """
        self.patient_manager = PatientManager()   # séquence des 15 patients
        self.save_manager = SaveManager()          # sauvegarde / chargement
        self.music_manager = MusicManager()        # ambiance sonore
        self.day_manager = DayManager()            # cycle des 5 jours

        self.music_manager.play_menu_music()

    def run(self):
        """
        BOUCLE PRINCIPALE DU JEU.
        Tourne à 60 FPS.
        """
        while self.running:
            temps_ecoule = self.clock.tick(self.FPS) / 1000.0

            self.handle_events()
            self.update(temps_ecoule)
            self.render()

            pygame.display.flip()

    def handle_events(self):
        """
        Gère les événements système..
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.current_state:
                self.current_state.handle_event(event)

    def update(self, dt):
        """
        BLoc permettant de gérer les animations, on utilise un systeme de mise a jour entre les frames.
        """
        if self.current_state:
            self.current_state.update(dt)

    def render(self):
        if self.current_state:
            self.screen.fill((0, 0, 0))
            self.current_state.render(self.screen)

    def change_state(self, new_state):
        """
        Permet de passer de la musique du menu a la musique du jeu principal.
        """
        self.current_state = new_state
        state_name = new_state.__class__.__name__

        etats_menu = ["MenuState", "CharacterSelectState"]

        if state_name in etats_menu:
            self.music_manager.play_menu_music()
        else:
            self.music_manager.play_game_music()

    def resource_path(self, relative_path):
        """
        Renvoie le chemin absolu d'un asset.
        Pour pouvoir fonctionner sur le dépot github et en compilation.exe.
        """
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)

        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        return os.path.join(base_path, relative_path)