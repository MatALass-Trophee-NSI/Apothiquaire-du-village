#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel


import pygame
import sys
import os

from src.game import Game


def resource_path(relative_path):
    """
    Récupère le chemin absolu des ressources.
    Fonctionne pour le mode dev ET pour PyInstaller.
    """
    try:
        # PyInstaller crée un dossier temporaire et stocke le chemin dans _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


def main():
    """ACCES AU JEU"""

    #Force Python à considérer le dossier temporaire de l'EXE comme le dossier racine
    if hasattr(sys, '_MEIPASS'):
        os.chdir(sys._MEIPASS)

    # Initialisation Pygame
    pygame.init()

    # Créer instance du jeu
    game = Game()

    # Lancer la boucle principale
    game.run()

    # Quitter proprement
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()