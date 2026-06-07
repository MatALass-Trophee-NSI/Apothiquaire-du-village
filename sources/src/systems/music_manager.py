import pygame
import os
from src.utils import get_asset_path


class MusicManager:
    """
Systeme pour gerer les musiques dans le jeu
    """

    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 4096)
        pygame.mixer.init()

        self.piste_en_cours = None

        self.volume_musique = 0.3
        self.volume_sfx     = 0.5

        self.VOLUME_MIN = 0.0
        self.VOLUME_MAX = 1.0
        self.VOLUME_PAS = 0.1

    def _chemin_musique(self, nom_fichier):
        """Construit le chemin absolu vers un fichier musical dans le dossier audio/music/."""
        return get_asset_path("audio", "music", nom_fichier)



    def augmenter_musique(self):
        self.volume_musique = min(self.VOLUME_MAX, round(self.volume_musique + self.VOLUME_PAS, 2))
        pygame.mixer.music.set_volume(self.volume_musique)

    def diminuer_musique(self):
        self.volume_musique = max(self.VOLUME_MIN, round(self.volume_musique - self.VOLUME_PAS, 2))
        pygame.mixer.music.set_volume(self.volume_musique)

    def set_volume_musique(self, valeur):
        self.volume_musique = max(self.VOLUME_MIN, min(self.VOLUME_MAX, valeur))
        pygame.mixer.music.set_volume(self.volume_musique)


    def augmenter_sfx(self):
        self.volume_sfx = min(self.VOLUME_MAX, round(self.volume_sfx + self.VOLUME_PAS, 2))

    def diminuer_sfx(self):
        self.volume_sfx = max(self.VOLUME_MIN, round(self.volume_sfx - self.VOLUME_PAS, 2))

    def set_volume_sfx(self, valeur):
        self.volume_sfx = max(self.VOLUME_MIN, min(self.VOLUME_MAX, valeur))


    def play_menu_music(self):
        """
        Lance la musique du menu
        """
        if self.piste_en_cours == "menu":
            return

        chemin = self._chemin_musique("Whispers_of_the_Verdant_Bloom.mp3")
        try:
            if os.path.exists(chemin):
                pygame.mixer.music.load(chemin)
                pygame.mixer.music.set_volume(self.volume_musique)
                pygame.mixer.music.play(-1)
                self.piste_en_cours = "menu"
        except Exception as e:
        #print de debbugage
            print(f"Impossible de charger la musique du menu : {e}")

    def play_game_music(self):
        """
        Lance la musique de jeu
        """
        if self.piste_en_cours == "game" and pygame.mixer.music.get_busy():
            return

        chemin = self._chemin_musique("game_theme.mp3")
        try:
            if os.path.exists(chemin):
                pygame.mixer.music.load(chemin)
                pygame.mixer.music.set_volume(self.volume_musique)
                pygame.mixer.music.play(-1)
                self.piste_en_cours = "game"
        except Exception as e:
            print(f"Impossible de charger la musique de jeu : {e}")

    def fade_out(self, duree_ms=1000):
#ON implément un systeme de fade out pour rendre la transition plus digeste
        pygame.mixer.music.fadeout(duree_ms)
        self.piste_en_cours = None

    def stop(self):
        """Arrêt immédiat de la musique sans fade out."""
        pygame.mixer.music.stop()
        self.piste_en_cours = None