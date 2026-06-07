import json
import os
import sys
from datetime import datetime
import pygame


def resource_path(relative_path):
    """
    Récupère le chemin absolu des ressources.
    """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class SaveManager:
    """
    Gère la sauvegarde et le chargement de la partie

    Les sauvegardes sont stockées dans un dossier persistant spécifique
    à l'OS pour survivre aux désinstallations et aux mises à jour.
    Compatible avec les versions .exe compilées avec PyInstaller.
    """

    def __init__(self):
        self.save_dir = self.get_save_directory()
        self.save_file = "save_game.json"
        self.ensure_save_directory()

    def get_save_directory(self):
        """
        Détermine le dossier de sauvegarde selon l'OS

        Windows: %APPDATA%/Apothicaire/saves
        macOS: ~/Library/Application Support/Apothicaire/saves
        Linux: ~/.local/share/Apothicaire/saves

        Ces emplacements persistent même si le jeu est désinstallé.
        """
        if sys.platform == "win32":
            base = os.path.join(os.getenv('APPDATA'), 'Apothicaire')
        elif sys.platform == "darwin":
            base = os.path.join(os.path.expanduser('~'), 'Library', 'Application Support', 'Apothicaire')
        else:
            base = os.path.join(os.path.expanduser('~'), '.local', 'share', 'Apothicaire')

        return os.path.join(base, 'saves')

    def ensure_save_directory(self):
        """
        Crée le dossier de sauvegarde s'il n'existe pas

        Appelé au démarrage pour garantir que l'emplacement est prêt.
        """
        try:
            os.makedirs(self.save_dir, exist_ok=True)
        except Exception as e:
        #print de debbugage
            print(f"Erreur création dossier saves : {e}")

    def get_save_path(self):
        """Retourne le chemin complet vers le fichier de sauvegarde"""
        return os.path.join(self.save_dir, self.save_file)

    def save_game(self, game):
        """
        Sauvegarde l'état actuel de la partie
        """
        try:
            # Récupérer l'état de l'échoppe si disponible
            apothicaire_state = None
            if hasattr(game.current_state, 'jour'):
                apothicaire_state = game.current_state

            save_data = {
                "version": "1.0",
                "timestamp": datetime.now().isoformat(),
                "player_gender": getattr(game, "player_gender", "femme"),
                "jour": game.day_manager.jour_actuel,
                "reputation": apothicaire_state.reputation if apothicaire_state else 50,
                "argent": apothicaire_state.argent if apothicaire_state else 0,
                "current_patient_index": game.patient_manager.current_index,
                "patient_results": game.patient_manager.patient_results,
                "patients_traites_aujourd_hui": game.day_manager.patients_traites_aujourd_hui,
            }

            save_path = self.get_save_path()

            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            #print debug
            print(f"Erreur sauvegarde : {e}")
            import traceback
            traceback.print_exc()
            return False

    def load_game(self, game):
        """
        Charge une sauvegarde existante

        """
        try:
            save_path = self.get_save_path()

            if not os.path.exists(save_path):
                return None

            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)

            # Restaurer le personnage choisi
            game.player_gender = save_data.get("player_gender", "femme")
            self.load_player_sprite(game)

            # Restaurer la progression
            game.patient_manager.current_index = save_data.get("current_patient_index", 0)
            game.patient_manager.patient_results = save_data.get("patient_results", {})
            game.day_manager.jour_actuel = save_data.get("jour", 1)
            game.day_manager.patients_traites_aujourd_hui = save_data.get("patients_traites_aujourd_hui", [])

            return save_data

        except Exception as e:
            print(f"Erreur chargement sauvegarde : {e}")
            import traceback
            traceback.print_exc()
            return None

    def load_player_sprite(self, game):
        """
        Charge le sprite du personnage choisi par le joueur

        """
        try:
            if game.player_gender == "femme":
                sprite_path = resource_path(os.path.join("assets", "images", "characters", "apothicaire-femme.png"))
            else:
                sprite_path = resource_path(os.path.join("assets", "images", "characters", "apothicaire-homme1.png"))

            sprite = pygame.image.load(sprite_path).convert_alpha()
            w, h = sprite.get_size()
            game.player_sprite = pygame.transform.scale(sprite, (w * 6, h * 6))

        except Exception as e:
        #print debug
            print(f"Erreur chargement sprite personnage : {e}")
            import traceback
            traceback.print_exc()
            game.player_sprite = None

    def has_save(self):
        """
        Vérifie si une sauvegarde existe

        """
        save_path = self.get_save_path()
        return os.path.exists(save_path)

    def delete_save(self):
        """
        Supprime la sauvegarde existante
        """
        save_path = self.get_save_path()

        try:
            if os.path.exists(save_path):
                os.remove(save_path)
                return True
            else:
                return False
        except Exception as e:
            return False