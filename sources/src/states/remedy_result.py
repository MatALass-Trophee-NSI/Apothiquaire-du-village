#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame

try:
    from src.utils import get_image_path
except ModuleNotFoundError:
    try:
        from utils import get_image_path
    except ModuleNotFoundError:
        def get_image_path(subfolder, filename):
            import os
            repertoire_courant = os.path.dirname(os.path.abspath(__file__))
            return os.path.join(repertoire_courant, "..", "assets", "images", subfolder, filename)


class RemedyResultState:
    """
    Écran de résultat après l'administration du remède
    """

    def __init__(self, game, previous_state, evaluation, plante1, plante2, patient):
        self.game = game
        self.previous_state = previous_state
        self.evaluation = evaluation
        self.plante1 = plante1
        self.plante2 = plante2
        self.patient = patient

        self.police_enorme = pygame.font.Font(None, 72)
        self.police_titre = pygame.font.Font(None, 48)
        self.police_texte = pygame.font.Font(None, 28)
        self.police_petite = pygame.font.Font(None, 22)
        self.police_bouton = pygame.font.Font(None, 30)

        self.charger_image_etoile()

        if evaluation["etoiles"] == 3:
            self.couleur_principale = (70, 180, 70)
        elif evaluation["etoiles"] == 2:
            self.couleur_principale = (200, 150, 50)
        else:
            self.couleur_principale = (180, 60, 60)

        self.bouton_continuer = pygame.Rect(0, 0, 300, 50)
        self.survol_bouton = False

        self.temps_ecoule = 0
        self.alpha_etoiles = [0, 0, 0]

    def charger_image_etoile(self):
        """Charge l'image de l'étoile dorée depuis les assets"""
        try:
            chemin_etoile = get_image_path("ui", "etoile.png")
            self.image_etoile = pygame.image.load(chemin_etoile).convert_alpha()
        except Exception as e:
            self.image_etoile = None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self.continuer()

        elif event.type == pygame.MOUSEMOTION:
            self.survol_bouton = self.bouton_continuer.collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.bouton_continuer.collidepoint(event.pos):
                self.continuer()

    def continuer(self):
        paiement_base = self.patient.get("paiement", 10)

        if self.evaluation["etoiles"] == 3:
            gain = paiement_base
        elif self.evaluation["etoiles"] == 2:
            gain = paiement_base // 2
        else:
            gain = 0

        apothicaire = getattr(self.previous_state, 'apothicaire_state', None)

        if apothicaire and hasattr(apothicaire, 'pieces'):
            apothicaire.pieces += gain

            resultat_text = "gueri" if self.evaluation["patient_gueri"] else "echec"
            patient_id = self.patient.get("id")
            self.game.patient_manager.record_result(patient_id, resultat_text)
            self.game.day_manager.patient_traite(patient_id)
            self.game.save_manager.save_game(self.game)

            self.game.change_state(apothicaire)
            apothicaire.check_end_of_day()
        else:
            print("[ERREUR] RemedyResultState: apothicaire_state introuvable dans previous_state")
            print(f"  previous_state = {self.previous_state}")
            # Dernier recours propre : revenir au menu plutôt que de perdre les pièces
            from src.states.menu import MenuState
            self.game.change_state(MenuState(self.game))

    def update(self, dt):
        self.temps_ecoule += dt

        for i in range(self.evaluation["etoiles"]):
            delai = i * 0.3
            if self.temps_ecoule > delai:
                progression = min(1.0, (self.temps_ecoule - delai) * 3)
                self.alpha_etoiles[i] = int(progression * 255)

    def render(self, screen):
        largeur, hauteur = screen.get_size()

        screen.fill((240, 230, 215))

        cadre = pygame.Rect(30, 30, largeur - 60, hauteur - 60)
        pygame.draw.rect(screen, (160, 115, 70), cadre, 4, border_radius=10)

        y = 80

        titre = self.police_titre.render("Resultat du Remede", True, (80, 60, 40))
        screen.blit(titre, titre.get_rect(centerx=largeur // 2, top=y))
        y += 80

        self.dessiner_etoiles(screen, largeur // 2, y)
        y += 120

        message = self.police_texte.render(self.evaluation["message"], True, self.couleur_principale)
        screen.blit(message, message.get_rect(centerx=largeur // 2, top=y))
        y += 60

        paiement_base = self.patient.get("paiement", 10)

        if self.evaluation["etoiles"] == 3:
            texte_paiement = f"Paiement : {paiement_base} pieces"
            couleur_paiement = (70, 180, 70)
        elif self.evaluation["etoiles"] == 2:
            texte_paiement = f"Paiement : {paiement_base // 2} pieces"
            couleur_paiement = (200, 150, 50)
        else:
            texte_paiement = "Aucun paiement"
            couleur_paiement = (180, 60, 60)

        paiement = self.police_texte.render(texte_paiement, True, couleur_paiement)
        screen.blit(paiement, paiement.get_rect(centerx=largeur // 2, top=y))
        y += 50

        pygame.draw.line(screen, (160, 115, 70), (80, y), (largeur - 80, y), 2)
        y += 30

        if self.evaluation["symptomes_soignes"]:
            titre_soignes = self.police_petite.render("Symptomes soignes :", True, (70, 150, 70))
            screen.blit(titre_soignes, (100, y))
            y += 30
            for symptome in self.evaluation["symptomes_soignes"]:
                texte = self.police_petite.render(f"  - {symptome.replace('_', ' ').capitalize()}", True, (60, 60, 60))
                screen.blit(texte, (120, y))
                y += 25
            y += 10

        if self.evaluation["symptomes_manques"]:
            titre_manques = self.police_petite.render("Symptomes non traites :", True, (180, 60, 60))
            screen.blit(titre_manques, (100, y))
            y += 30
            for symptome in self.evaluation["symptomes_manques"]:
                texte = self.police_petite.render(f"  - {symptome.replace('_', ' ').capitalize()}", True, (60, 60, 60))
                screen.blit(texte, (120, y))
                y += 25
            y += 10

        if self.evaluation["effets_secondaires_restants"]:
            titre_effets = self.police_petite.render("Effets secondaires :", True, (200, 120, 50))
            screen.blit(titre_effets, (100, y))
            y += 30
            for effet in self.evaluation["effets_secondaires_restants"]:
                texte = self.police_petite.render(f"  - {effet.replace('_', ' ').capitalize()}", True, (60, 60, 60))
                screen.blit(texte, (120, y))
                y += 25

        self.bouton_continuer.center = (largeur // 2, hauteur - 80)
        couleur_bouton = (100, 180, 100) if self.survol_bouton else (80, 150, 80)
        pygame.draw.rect(screen, couleur_bouton, self.bouton_continuer, border_radius=8)
        pygame.draw.rect(screen, (50, 100, 50), self.bouton_continuer, 3, border_radius=8)

        texte_bouton = self.police_bouton.render("Continuer", True, (255, 255, 255))
        screen.blit(texte_bouton, texte_bouton.get_rect(center=self.bouton_continuer.center))

    def dessiner_etoiles(self, screen, centre_x, centre_y):
        """Affiche les étoiles avec animation d'apparition"""
        if not self.image_etoile:
            return

        taille_etoile = 60
        espacement = 80
        position_debut_x = centre_x - espacement

        for i in range(3):
            x = position_debut_x + i * espacement
            alpha = self.alpha_etoiles[i] if i < self.evaluation["etoiles"] else 80

            if alpha > 0:
                image_redimensionnee = pygame.transform.scale(self.image_etoile, (taille_etoile, taille_etoile))
                image_redimensionnee.set_alpha(alpha)
                rect = image_redimensionnee.get_rect(center=(x, centre_y))
                screen.blit(image_redimensionnee, rect)


