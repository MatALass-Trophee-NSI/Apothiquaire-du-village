import os
import sys


def get_project_root():
    """
    Obtenir le chemin absolu de la racine du projet pour que le projet fonctionne sur le depot github
    """
    if hasattr(sys, '_MEIPASS'):
        # Mode exécutable PyInstaller
        return sys._MEIPASS
    else:
        # Mode développement
        current_file = os.path.abspath(__file__)  # utils.py
        src_dir = os.path.dirname(current_file)  # src/
        project_root = os.path.dirname(src_dir)  # racine
        return project_root


def get_data_path(filename):
    root = get_project_root()
    return os.path.join(root, "data", filename)


def get_asset_path(*path_parts):
    """
    Obtenir le chemin absolu d'un asset
    """
    root = get_project_root()
    return os.path.join(root, "assets", *path_parts)


def get_image_path(subfolder, filename):
    """Raccourci pour les images"""
    return get_asset_path("images", subfolder, filename)


def get_sound_path(subfolder, filename):
    """Raccourci pour les sons"""
    return get_asset_path("audio", subfolder, filename)