#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import json
import os
import math



# Plantes affichées par demi-page (gauche ou droite)
PLANTES_PAR_PAGE = 5

# Palette du grimoire
COULEUR_FOND          = (30, 20, 10)
COULEUR_ENCRE         = (55, 30, 8)
COULEUR_ENCRE_CLAIRE  = (110, 78, 38)
COULEUR_OR            = (155, 108, 38)
COULEUR_BOUTON_VALIDER = (80, 140, 80)
COULEUR_BOUTON_ANNULER = (210, 60, 60)

# Taille des popups
POPUP_LARGEUR        = 520
POPUP_HAUTEUR_NORMAL = 420
POPUP_HAUTEUR_SECOND = 330


try:
    from src.utils import get_data_path as _get_data_path, get_image_path as _get_image_path
    get_data_path  = _get_data_path
    get_image_path = _get_image_path
except ModuleNotFoundError:
    try:
        from utils import get_data_path as _get_data_path, get_image_path as _get_image_path
        get_data_path  = _get_data_path
        get_image_path = _get_image_path
    except ModuleNotFoundError:
        def get_data_path(nom_fichier):
            repertoire_courant = os.path.dirname(os.path.abspath(__file__))
            return os.path.join(repertoire_courant, "..", "data", nom_fichier)

        def get_image_path(subfolder, filename):
            repertoire_courant = os.path.dirname(os.path.abspath(__file__))
            return os.path.join(repertoire_courant, "..", "assets", "images", subfolder, filename)


def decouper_texte_en_lignes(texte, police, largeur_max):
    """
    Découpe un texte long en plusieurs lignes pour qu'il tienne dans une zone donnée.
    Retourne une liste de chaînes prêtes à être affichées.
    """
    mots = texte.split()
    lignes = []
    ligne_courante = ""

    for mot in mots:
        ligne_candidate = (ligne_courante + " " + mot).strip()
        if police.size(ligne_candidate)[0] <= largeur_max:
            ligne_courante = ligne_candidate
        else:
            if ligne_courante:
                lignes.append(ligne_courante)
            ligne_courante = mot

    if ligne_courante:
        lignes.append(ligne_courante)

    return lignes


def charger_son_tournage_page():
    """
    Cherche le fichier page_turn.mp3 à plusieurs emplacements possibles.
    Retourne le son chargé, ou None si introuvable.
    """
    if not pygame.mixer.get_init():
        return None

    chemins_candidats = []

    try:
        chemins_candidats.append(get_data_path(os.path.join("sounds", "page_turn.mp3")))
        chemins_candidats.append(get_data_path("page_turn.mp3"))
    except Exception:
        pass

    repertoire_courant = os.path.dirname(os.path.abspath(__file__))
    chemins_candidats += [
        os.path.join(repertoire_courant, "sounds", "page_turn.mp3"),
        os.path.join(repertoire_courant, "..", "sounds", "page_turn.mp3"),
        os.path.join(repertoire_courant, "..", "data", "sounds", "page_turn.mp3"),
        os.path.join(repertoire_courant, "page_turn.mp3"),
    ]

    for chemin in chemins_candidats:
        if os.path.isfile(chemin):
            try:
                son = pygame.mixer.Sound(chemin)
                son.set_volume(0.6)
                return son
            except Exception:
                pass

    return None



class PopupPlante:
    """
    Fenêtre affichée au clic sur une plante.
    """

    def __init__(self, plante, largeur_ecran, hauteur_ecran, mode="normal"):
        self.plante = plante
        self.mode   = mode

        self.police_titre      = pygame.font.Font(None, 34)
        self.police_sous_titre = pygame.font.Font(None, 20)
        self.police_texte      = pygame.font.Font(None, 22)
        self.police_petite     = pygame.font.Font(None, 19)
        self.police_bouton     = pygame.font.Font(None, 22)

        self.popup_largeur = POPUP_LARGEUR
        self.popup_hauteur = POPUP_HAUTEUR_SECOND if mode == "second" else POPUP_HAUTEUR_NORMAL
        self.popup_x = (largeur_ecran - self.popup_largeur) // 2
        self.popup_y = (hauteur_ecran - self.popup_hauteur) // 2

        self.bouton_fermeture_rect = pygame.Rect(
            self.popup_x + self.popup_largeur - 34,
            self.popup_y + 8,
            26, 26
        )

        if mode == "consultation":
            self.bouton_texte = None
            self.bouton_rect  = None
        else:
            self.bouton_texte = (
                "Ajouter pour completer le remede" if mode == "second"
                else "Ajouter pour fabriquer le remede"
            )
            largeur_bouton, hauteur_bouton = 330, 36
            self.bouton_rect = pygame.Rect(
                self.popup_x + (self.popup_largeur - largeur_bouton) // 2,
                self.popup_y + self.popup_hauteur - 50,
                largeur_bouton, hauteur_bouton
            )

        self.survol_bouton = False
        self.action = None  # 'close' | 'add' | None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            if self.bouton_rect:
                self.survol_bouton = self.bouton_rect.collidepoint(event.pos)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.bouton_fermeture_rect.collidepoint(event.pos):
                self.action = "close"
            elif self.bouton_rect and self.bouton_rect.collidepoint(event.pos):
                self.action = "add"
            else:
                rect_popup = pygame.Rect(self.popup_x, self.popup_y, self.popup_largeur, self.popup_hauteur)
                if not rect_popup.collidepoint(event.pos):
                    self.action = "close"

    def render(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        rect_popup = pygame.Rect(self.popup_x, self.popup_y, self.popup_largeur, self.popup_hauteur)
        pygame.draw.rect(screen, (245, 232, 200), rect_popup, border_radius=6)
        pygame.draw.rect(screen, (160, 110, 50), rect_popup, 3, border_radius=6)

        pygame.draw.rect(screen, (160, 50, 50), self.bouton_fermeture_rect, border_radius=4)
        surface_x = self.police_bouton.render("X", True, (255, 255, 255))
        screen.blit(surface_x, surface_x.get_rect(center=self.bouton_fermeture_rect.center))

        x, y = self.popup_x + 22, self.popup_y + 18

        surface_nom = self.police_titre.render(self.plante.get("nom", "Inconnu"), True, (80, 40, 10))
        screen.blit(surface_nom, (x, y))
        y += 34

        surface_scientifique = self.police_sous_titre.render(
            f"- {self.plante.get('nom_scientifique', '')} -", True, (130, 100, 60)
        )
        screen.blit(surface_scientifique, (x + 2, y))
        y += 37

        if "symptomes" in self.plante:
            label_type   = "Soigne :"
            donnees_type = self.plante["symptomes"]
        else:
            label_type   = "Stabilise :"
            donnees_type = self.plante.get("proprietes_stabilisatrices", [])

        screen.blit(self.police_texte.render(label_type, True, (80, 40, 10)), (x, y))
        y += 22

        texte_effets = ", ".join(donnees_type) if isinstance(donnees_type, list) else str(donnees_type)
        screen.blit(self.police_petite.render("   " + texte_effets, True, (60, 35, 10)), (x, y))
        y += 25

        screen.blit(self.police_texte.render("Preparation :", True, (80, 40, 10)), (x, y))
        y += 22

        texte_preparation = self.plante.get("preparation", "Aucune instruction disponible.")
        for ligne in decouper_texte_en_lignes(texte_preparation, self.police_petite, self.popup_largeur - 44):
            screen.blit(self.police_petite.render("   " + ligne, True, (60, 35, 10)), (x, y))
            y += 17

        effets_secondaires = self.plante.get("effets_secondaires", [])
        if self.mode == "normal" and effets_secondaires:
            y += 8
            screen.blit(self.police_texte.render("Effets secondaires :", True, (150, 40, 40)), (x, y))
            y += 22

            texte_effets_sec = (
                ", ".join(effets_secondaires) if isinstance(effets_secondaires, list)
                else effets_secondaires
            )
            for ligne in decouper_texte_en_lignes(texte_effets_sec, self.police_petite, self.popup_largeur - 44):
                screen.blit(self.police_petite.render("   " + ligne, True, (140, 40, 40)), (x, y))
                y += 17

        if self.mode == "consultation":
            message = self.police_petite.render("(Mode consultation - Lecture seule)", True, (120, 100, 80))
            rect_message = message.get_rect(
                centerx=self.popup_x + self.popup_largeur // 2,
                bottom=self.popup_y + self.popup_hauteur - 20
            )
            screen.blit(message, rect_message)
        elif self.bouton_rect and self.bouton_texte:
            couleur_bouton = (60, 110, 60) if self.survol_bouton else COULEUR_BOUTON_VALIDER
            pygame.draw.rect(screen, couleur_bouton, self.bouton_rect, border_radius=6)
            pygame.draw.rect(screen, (40, 80, 40), self.bouton_rect, 2, border_radius=6)
            surface_bouton = self.police_bouton.render(self.bouton_texte, True, (255, 255, 240))
            screen.blit(surface_bouton, surface_bouton.get_rect(center=self.bouton_rect.center))


class PopupConfirmation:
    """
    Affiche les deux plantes choisies côte à côte et demande une confirmation
    avant de lancer la préparation.
    """

    def __init__(self, premiere_plante, deuxieme_plante, largeur_ecran, hauteur_ecran):
        self.premiere_plante = premiere_plante
        self.deuxieme_plante = deuxieme_plante

        self.police_titre    = pygame.font.Font(None, 30)
        self.police_texte    = pygame.font.Font(None, 22)
        self.police_petite   = pygame.font.Font(None, 19)
        self.police_bouton   = pygame.font.Font(None, 24)
        self.police_question = pygame.font.Font(None, 26)

        self.largeur = 700
        self.hauteur = 480
        self.x = (largeur_ecran - self.largeur) // 2
        self.y = (hauteur_ecran - self.hauteur) // 2

        self.bouton_oui_rect = pygame.Rect(self.x + self.largeur // 2 - 130, self.y + self.hauteur - 55, 100, 36)
        self.bouton_non_rect = pygame.Rect(self.x + self.largeur // 2 + 30,  self.y + self.hauteur - 55, 100, 36)

        self.survol_oui = False
        self.survol_non = False
        self.action = None  # 'oui' | 'non' | None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.survol_oui = self.bouton_oui_rect.collidepoint(event.pos)
            self.survol_non = self.bouton_non_rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.bouton_oui_rect.collidepoint(event.pos):
                self.action = "oui"
            elif self.bouton_non_rect.collidepoint(event.pos):
                self.action = "non"

    def render(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        rect_fond = pygame.Rect(self.x, self.y, self.largeur, self.hauteur)
        pygame.draw.rect(screen, (245, 232, 200), rect_fond, border_radius=8)
        pygame.draw.rect(screen, (160, 110, 50), rect_fond, 3, border_radius=8)
        pygame.draw.rect(screen, (180, 130, 70), rect_fond.inflate(-16, -16), 1, border_radius=6)

        surface_titre = self.police_titre.render("Votre Remede", True, (80, 40, 10))
        screen.blit(surface_titre, surface_titre.get_rect(centerx=self.x + self.largeur // 2, top=self.y + 16))

        pygame.draw.line(screen, (160, 110, 50), (self.x + 20, self.y + 50), (self.x + self.largeur - 20, self.y + 50), 1)

        x_milieu       = self.x + self.largeur // 2
        largeur_colonne = self.largeur // 2 - 30

        pygame.draw.line(screen, (160, 110, 50), (x_milieu, self.y + 55), (x_milieu, self.y + self.hauteur - 70), 2)
        pygame.draw.circle(screen, (160, 110, 50), (x_milieu, self.y + 55), 5)
        pygame.draw.circle(screen, (160, 110, 50), (x_milieu, self.y + self.hauteur - 70), 5)

        self._dessiner_colonne(screen, self.premiere_plante, self.x + 20,      self.y + 60, largeur_colonne, afficher_effets=True)
        self._dessiner_colonne(screen, self.deuxieme_plante, x_milieu + 10, self.y + 60, largeur_colonne, afficher_effets=False)

        y_question = self.y + self.hauteur - 80
        pygame.draw.line(screen, (160, 110, 50), (self.x + 20, y_question - 8),
                         (self.x + self.largeur - 20, y_question - 8), 1)
        surface_question = self.police_question.render("Etes-vous sur de votre choix ?", True, (60, 35, 10))
        screen.blit(surface_question, surface_question.get_rect(centerx=x_milieu, top=y_question))

        couleur_oui = (40, 130, 40) if self.survol_oui else (60, 160, 60)
        pygame.draw.rect(screen, couleur_oui, self.bouton_oui_rect, border_radius=6)
        pygame.draw.rect(screen, (20, 80, 20), self.bouton_oui_rect, 2, border_radius=6)
        surface_oui = self.police_bouton.render("Oui", True, (0, 0, 0))
        screen.blit(surface_oui, surface_oui.get_rect(center=self.bouton_oui_rect.center))

        couleur_non = (180, 40, 40) if self.survol_non else (210, 60, 60)
        pygame.draw.rect(screen, couleur_non, self.bouton_non_rect, border_radius=6)
        pygame.draw.rect(screen, (120, 20, 20), self.bouton_non_rect, 2, border_radius=6)
        surface_non = self.police_bouton.render("Non", True, (0, 0, 0))
        screen.blit(surface_non, surface_non.get_rect(center=self.bouton_non_rect.center))

    def _dessiner_colonne(self, screen, plante, x, y, largeur, afficher_effets=False):
        surface_nom = self.police_texte.render(plante.get("nom", "Inconnu"), True, (60, 30, 0))
        screen.blit(surface_nom, (x, y))
        y += 25

        symptomes = plante.get("symptomes") or plante.get("proprietes_stabilisatrices") or []
        label = "Soigne :" if "symptomes" in plante else "Stabilise :"
        screen.blit(self.police_petite.render(label, True, (100, 70, 30)), (x, y))
        y += 18

        for symptome in symptomes:
            texte_propre = symptome.replace("_", " ")
            screen.blit(self.police_petite.render(texte_propre, True, (80, 50, 20)), (x + 5, y))
            y += 16

        if afficher_effets:
            y += 10
            effets = plante.get("effets_secondaires", [])
            if effets:
                screen.blit(self.police_petite.render("Effets secondaires :", True, (150, 50, 50)), (x, y))
                y += 18

                texte_effets = ", ".join(effets) if isinstance(effets, list) else effets
                lignes = decouper_texte_en_lignes(texte_effets, self.police_petite, largeur - 10)

                for ligne in lignes[:2]:
                    screen.blit(self.police_petite.render(ligne, True, (140, 40, 40)), (x + 5, y))
                    y += 16



class EcranPreparation:
    """
    S'affiche après validation du remède.
    Donne les instructions de préparation pour chaque plante avant le mini-jeu.
    """

    def __init__(self, premiere_plante, deuxieme_plante, patient, largeur_ecran, hauteur_ecran):
        self.premiere_plante  = premiere_plante
        self.deuxieme_plante  = deuxieme_plante
        self.patient          = patient
        self.largeur_ecran    = largeur_ecran
        self.hauteur_ecran    = hauteur_ecran

        self.police_grande = pygame.font.Font(None, 52)
        self.police_titre  = pygame.font.Font(None, 32)
        self.police_texte  = pygame.font.Font(None, 24)
        self.police_petite = pygame.font.Font(None, 20)
        self.police_bouton = pygame.font.Font(None, 26)

        largeur_bouton, hauteur_bouton = 280, 42
        self.bouton_administrer_rect = pygame.Rect(
            (largeur_ecran - largeur_bouton) // 2,
            hauteur_ecran - 80,
            largeur_bouton, hauteur_bouton
        )
        self.survol_bouton = False
        self.action = None  # 'administrer' | None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.survol_bouton = self.bouton_administrer_rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.bouton_administrer_rect.collidepoint(event.pos):
                self.action = "administrer"

    def render(self, screen):
        screen.fill((232, 218, 185))

        cadre_exterieur = pygame.Rect(15, 15, self.largeur_ecran - 30, self.hauteur_ecran - 30)
        pygame.draw.rect(screen, (160, 115, 45), cadre_exterieur, 3, border_radius=8)

        surface_titre = self.police_grande.render("Preparation du Remede", True, (80, 40, 10))
        screen.blit(surface_titre, surface_titre.get_rect(centerx=self.largeur_ecran // 2, top=40))

        if self.premiere_plante.get("type") == "medicinale":
            plante_medicinale     = self.premiere_plante
            plante_stabilisatrice = self.deuxieme_plante
        else:
            plante_medicinale     = self.deuxieme_plante
            plante_stabilisatrice = self.premiere_plante

        y = 120
        titre_medicinale = self.police_titre.render(
            f"{plante_medicinale['nom']} (Plante Medicinale)", True, (70, 130, 70)
        )
        screen.blit(titre_medicinale, (50, y))
        y += 35

        for ligne in decouper_texte_en_lignes(plante_medicinale["preparation"], self.police_petite,
                                              self.largeur_ecran - 100):
            screen.blit(self.police_petite.render(ligne, True, (60, 50, 40)), (70, y))
            y += 20
        y += 20

        titre_stabilisatrice = self.police_titre.render(
            f"{plante_stabilisatrice['nom']} (Stabilisatrice)", True, (100, 100, 180)
        )
        screen.blit(titre_stabilisatrice, (50, y))
        y += 35

        for ligne in decouper_texte_en_lignes(plante_stabilisatrice["preparation"], self.police_petite,
                                              self.largeur_ecran - 100):
            screen.blit(self.police_petite.render(ligne, True, (60, 50, 40)), (70, y))
            y += 20

        y += 30
        pygame.draw.line(screen, (160, 110, 50), (40, y), (self.largeur_ecran - 40, y), 2)
        y += 20

        note = self.police_texte.render(
            "Melangez les deux preparations et administrez au patient.", True, (100, 60, 20)
        )
        screen.blit(note, note.get_rect(centerx=self.largeur_ecran // 2, top=y))

        couleur_bouton = (70, 150, 70) if self.survol_bouton else (90, 170, 90)
        pygame.draw.rect(screen, couleur_bouton, self.bouton_administrer_rect, border_radius=8)
        pygame.draw.rect(screen, (40, 100, 40), self.bouton_administrer_rect, 2, border_radius=8)
        surface_bouton = self.police_bouton.render("Administrer le remede", True, (255, 255, 255))
        screen.blit(surface_bouton, surface_bouton.get_rect(center=self.bouton_administrer_rect.center))


class PanneauSelection:
    """
    Petit panneau en bas à gauche qui rappelle la première plante choisie
    """

    def __init__(self):
        self.police_titre  = pygame.font.Font(None, 22)
        self.police_petite = pygame.font.Font(None, 18)
        self.police_x      = pygame.font.Font(None, 22)
        self.plante_choisie       = None
        self.bouton_annuler_rect  = None
        self.action = None  # 'cancel' | None

    def definir_plante(self, plante):
        self.plante_choisie = plante
        self.action = None

    def vider(self):
        self.plante_choisie = None

    def handle_event(self, event):
        if not self.plante_choisie:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.bouton_annuler_rect and self.bouton_annuler_rect.collidepoint(event.pos):
                self.action = "cancel"

    def render(self, screen):
        if not self.plante_choisie:
            return

        largeur_ecran, hauteur_ecran = screen.get_size()
        largeur_panneau = 260
        hauteur_panneau = 120
        x_panneau = 10
        y_panneau = hauteur_ecran - hauteur_panneau - 10

        fond = pygame.Surface((largeur_panneau, hauteur_panneau), pygame.SRCALPHA)
        fond.fill((245, 228, 190, 220))
        screen.blit(fond, (x_panneau, y_panneau))
        pygame.draw.rect(screen, (160, 110, 50), (x_panneau, y_panneau, largeur_panneau, hauteur_panneau), 2,
                         border_radius=6)

        self.bouton_annuler_rect = pygame.Rect(x_panneau + largeur_panneau - 26, y_panneau + 4, 22, 22)
        pygame.draw.rect(screen, (200, 50, 50), self.bouton_annuler_rect, border_radius=4)
        surface_x = self.police_x.render("X", True, (255, 255, 255))
        screen.blit(surface_x, surface_x.get_rect(center=self.bouton_annuler_rect.center))

        screen.blit(self.police_titre.render("1ere plante choisie :", True, (80, 40, 10)),
                    (x_panneau + 8, y_panneau + 8))
        screen.blit(self.police_titre.render(self.plante_choisie.get("nom", "Inconnue"), True, (55, 28, 5)),
                    (x_panneau + 8, y_panneau + 30))
        screen.blit(self.police_petite.render("Effets :", True, (150, 40, 40)), (x_panneau + 8, y_panneau + 54))

        effets_bruts = self.plante_choisie.get("effets_secondaires", [])
        texte_effets = ", ".join(effets_bruts) if isinstance(effets_bruts, list) else str(effets_bruts)
        if not texte_effets:
            texte_effets = "Aucun effet connu"

        lignes  = decouper_texte_en_lignes(texte_effets, self.police_petite, largeur_panneau - 16)
        y_ligne = y_panneau + 68
        for ligne in lignes[:2]:
            screen.blit(self.police_petite.render(ligne, True, (140, 40, 40)), (x_panneau + 8, y_ligne))
            y_ligne += 16



class GrimoireState:
    """
    Écran du grimoire avec liste de plantes sur double-pages.

    Deux modes :
    - 'consultation' : le joueur consulte les fiches librement.
    - 'traitement'   : le joueur doit choisir une plante médicinale + une stabilisatrice
                       pour préparer un remède destiné au patient en cours.
    """

    def __init__(self, jeu, etat_precedent, patient=None):
        self.jeu            = jeu
        self.etat_precedent = etat_precedent
        self.patient        = patient

        self.mode          = "traitement" if patient else "consultation"
        self.plantes       = self._charger_plantes()
        self.page_courante = 0

        self.police_titre        = pygame.font.Font(None, 32)
        self.police_sous_titre   = pygame.font.Font(None, 20)
        self.police_plante       = pygame.font.Font(None, 24)
        self.police_scientifique = pygame.font.Font(None, 17)
        self.police_petite       = pygame.font.Font(None, 18)
        self.police_page         = pygame.font.Font(None, 20)

        # Suivi de la sélection des plantes pour le remède
        self.phase_selection  = 0   # 0=rien | 1=1ère choisie | 2=confirmation | 3=préparation
        self.premiere_plante  = None
        self.deuxieme_plante  = None

        self.popup_plante       = None
        self.popup_confirmation = None
        self.ecran_preparation  = None
        self.panneau_selection  = PanneauSelection()

        self.rects_plantes   = []
        self.index_survole   = -1

        self.son_tournage_page = charger_son_tournage_page()
        self.charger_image_grimoire()

    def charger_image_grimoire(self):
        """Charge le fond du grimoire ouvert. Le jeu reste fonctionnel si l'image est absente."""
        try:
            grimoire_path = get_image_path("ui", "grimoire.png")
            self.grimoire_image = pygame.image.load(grimoire_path).convert_alpha()
        except Exception as e:
            self.grimoire_image = None

    def _jouer_son_page(self):
        if self.son_tournage_page:
            self.son_tournage_page.play()

    def _charger_plantes(self):
        try:
            chemin_json = get_data_path("plantes.json")
            with open(chemin_json, "r", encoding="utf-8") as fichier:
                donnees = json.load(fichier)
                return donnees["plantes"]
        except FileNotFoundError:
            return []
        except json.JSONDecodeError:
            return []
        except KeyError:
            return []

    @property
    def nb_double_pages(self):
        return math.ceil(len(self.plantes) / (PLANTES_PAR_PAGE * 2))



    def handle_event(self, event):
        # Les écrans superposés ont la priorité absolue
        if self.ecran_preparation:
            self.ecran_preparation.handle_event(event)
            if self.ecran_preparation.action == "administrer":
                self._lancer_mini_jeu()
            return

        if self.popup_confirmation:
            self.popup_confirmation.handle_event(event)
            if self.popup_confirmation.action == "oui":
                self._confirmer_remede()
            elif self.popup_confirmation.action == "non":
                self._annuler_selection_complete()
            return

        if self.panneau_selection.plante_choisie:
            self.panneau_selection.handle_event(event)
            if self.panneau_selection.action == "cancel":
                self._annuler_premiere_selection()
                return

        if self.popup_plante:
            self.popup_plante.handle_event(event)
            if self.popup_plante.action == "close":
                self.popup_plante = None
            elif self.popup_plante.action == "add":
                self._ajouter_plante_au_remede(self.popup_plante.plante)
                self.popup_plante = None
            return

        if event.type == pygame.KEYDOWN:
            self._gerer_clavier(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._gerer_clic_souris(event)

        if event.type == pygame.MOUSEMOTION:
            self._mettre_a_jour_survol(event)

    def _gerer_clavier(self, event):
        """Flèches / A-D pour tourner les pages"""
        if event.key in (pygame.K_RIGHT, pygame.K_d):
            if self.page_courante < self.nb_double_pages - 1:
                self.page_courante += 1
                self._jouer_son_page()
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            if self.page_courante > 0:
                self.page_courante -= 1
                self._jouer_son_page()
        elif event.key == pygame.K_ESCAPE:

            if self.mode == "traitement":
                return  # Ne rien faire



            if self.page_courante > 0:
                self.page_courante -= 1
                self._jouer_son_page()
            else:
                self._retourner_etat_precedent()

    def _retourner_etat_precedent(self):
        if self.patient:
            from src.states.client import ClientState
            self.jeu.change_state(ClientState(self.jeu, self.etat_precedent, self.patient))
        else:
            self.jeu.change_state(self.etat_precedent)

    def _gerer_clic_souris(self, event):
        largeur, hauteur = pygame.display.get_surface().get_size()

        livre_largeur = int(largeur * 0.85)
        livre_hauteur = int(hauteur * 0.85)
        livre_x = (largeur - livre_largeur) // 2
        livre_y = (hauteur - livre_hauteur) // 2

        y_milieu_livre = livre_y + livre_hauteur // 2

        rect_fleche_gauche = pygame.Rect(livre_x - 50,                    y_milieu_livre - 25, 40, 50)
        rect_fleche_droite = pygame.Rect(livre_x + livre_largeur + 10, y_milieu_livre - 25, 40, 50)

        if rect_fleche_gauche.collidepoint(event.pos) and self.page_courante > 0:
            self.page_courante -= 1
            self._jouer_son_page()
        elif rect_fleche_droite.collidepoint(event.pos) and self.page_courante < self.nb_double_pages - 1:
            self.page_courante += 1
            self._jouer_son_page()
        else:
            for rect, plante in self.rects_plantes:
                if rect.collidepoint(event.pos):
                    self._ouvrir_popup_plante(plante)
                    break

    def _mettre_a_jour_survol(self, event):
        self.index_survole = -1
        for index, (rect, _) in enumerate(self.rects_plantes):
            if rect.collidepoint(event.pos):
                self.index_survole = index
                break

    def _ouvrir_popup_plante(self, plante):
        if self.mode == "consultation":
            mode_popup = "consultation"
        else:
            mode_popup = "second" if self.phase_selection == 1 else "normal"

        largeur, hauteur = pygame.display.get_surface().get_size()
        self.popup_plante = PopupPlante(plante, largeur, hauteur, mode=mode_popup)

    def _ajouter_plante_au_remede(self, plante):
        """
        Phase 0 → première plante enregistrée.
        Phase 1 → deuxième plante (doit être de type différent).
        """
        if self.phase_selection == 0:
            self.premiere_plante = plante
            self.phase_selection = 1
            self.panneau_selection.definir_plante(plante)

        elif self.phase_selection == 1:
            type_premiere = self.premiere_plante.get("type", "medicinale")
            type_deuxieme = plante.get("type", "medicinale")

            if type_premiere == type_deuxieme:
                return  # Il faut une médicinale ET une stabilisatrice

            self.deuxieme_plante = plante
            self.phase_selection = 2
            largeur, hauteur = pygame.display.get_surface().get_size()
            self.popup_confirmation = PopupConfirmation(
                self.premiere_plante, self.deuxieme_plante, largeur, hauteur
            )

    def _confirmer_remede(self):
        largeur, hauteur = pygame.display.get_surface().get_size()
        self.ecran_preparation = EcranPreparation(
            self.premiere_plante, self.deuxieme_plante,
            self.patient, largeur, hauteur
        )
        self.popup_confirmation = None
        self.phase_selection    = 3

    def _annuler_selection_complete(self):
        self.phase_selection  = 0
        self.premiere_plante  = None
        self.deuxieme_plante  = None
        self.popup_confirmation = None
        self.panneau_selection.vider()

    def _annuler_premiere_selection(self):
        self.phase_selection = 0
        self.premiere_plante = None
        self.panneau_selection.vider()

    def _lancer_mini_jeu(self):
        if self.premiere_plante.get("type") == "medicinale":
            plante_medicinale     = self.premiere_plante
            plante_stabilisatrice = self.deuxieme_plante
        else:
            plante_medicinale     = self.deuxieme_plante
            plante_stabilisatrice = self.premiere_plante

        from src.states.minigame_sequence import MinigameSequenceState
        sequence = MinigameSequenceState(
            self.jeu, self.etat_precedent,
            plante_medicinale, plante_stabilisatrice, self.patient
        )
        self.jeu.change_state(sequence)



    def update(self, dt):
        pass

    def render(self, screen):
        largeur, hauteur = screen.get_size()
        self.rects_plantes = []

        if self.ecran_preparation:
            self.ecran_preparation.render(screen)
            return

        screen.fill(COULEUR_FOND)

        livre_largeur = int(largeur * 0.85)
        livre_hauteur = int(hauteur * 0.85)
        livre_x = (largeur - livre_largeur) // 2
        livre_y = (hauteur - livre_hauteur) // 2

        if self.grimoire_image:
            grimoire_scaled = pygame.transform.scale(self.grimoire_image, (livre_largeur, livre_hauteur))
            screen.blit(grimoire_scaled, (livre_x, livre_y))

        # Marges internes mesurées à partir de l'image du grimoire
        marge_haut   = int(livre_hauteur * 0.18)
        marge_bas    = int(livre_hauteur * 0.14)
        marge_cotes  = int(livre_largeur * 0.10)

        demi_largeur = livre_largeur // 2

        page_gauche_x = livre_x + marge_cotes
        page_droite_x = livre_x + demi_largeur + marge_cotes // 2

        zone_largeur = demi_largeur - int(marge_cotes * 1.5)

        centre_page_gauche = page_gauche_x + zone_largeur // 2
        centre_page_droite = page_droite_x + zone_largeur // 2

        index_debut = self.page_courante * PLANTES_PAR_PAGE * 2

        if self.mode == "consultation":
            texte_mode = self.police_petite.render("Mode Consultation - Lecture seule", True, (200, 180, 140))
        else:
            texte_mode = self.police_petite.render("Mode Traitement - Selectionnez 2 plantes", True, (140, 200, 140))
        screen.blit(texte_mode, texte_mode.get_rect(centerx=largeur // 2, top=livre_y - 30))

        # --- PAGE GAUCHE ---
        y_titre_gauche = livre_y + marge_haut
        titre_gauche = self.police_titre.render("Grimoire des Plantes", True, COULEUR_OR)
        screen.blit(titre_gauche, titre_gauche.get_rect(centerx=centre_page_gauche, top=y_titre_gauche))

        sous_titre_gauche = self.police_sous_titre.render("~ Medecines du Sahel ~", True, COULEUR_ENCRE_CLAIRE)
        screen.blit(sous_titre_gauche, sous_titre_gauche.get_rect(centerx=centre_page_gauche, top=y_titre_gauche + 35))

        hauteur_entetes = 65  # titre + sous-titre
        y_liste_gauche = y_titre_gauche + hauteur_entetes

        # Zone disponible pour la liste : entre y_liste et le bas de la marge
        zone_hauteur_liste = livre_hauteur - marge_haut - marge_bas - hauteur_entetes

        largeur_liste = demi_largeur - marge_cotes * 2 - 20

        plantes_page_gauche = self.plantes[index_debut: index_debut + PLANTES_PAR_PAGE]
        self._dessiner_liste_plantes(
            screen, plantes_page_gauche,
            page_gauche_x, y_liste_gauche,
            largeur_liste, zone_hauteur_liste
        )

        # --- PAGE DROITE ---
        y_titre_droite = livre_y + marge_haut
        titre_droite = self.police_titre.render("Plantes Medicinales", True, COULEUR_OR)
        screen.blit(titre_droite, titre_droite.get_rect(centerx=centre_page_droite, top=y_titre_droite))

        sous_titre_droite = self.police_sous_titre.render("~ Cliquez pour les details ~", True, COULEUR_ENCRE_CLAIRE)
        screen.blit(sous_titre_droite, sous_titre_droite.get_rect(centerx=centre_page_droite, top=y_titre_droite + 35))

        y_liste_droite = y_titre_droite + hauteur_entetes

        plantes_page_droite = self.plantes[index_debut + PLANTES_PAR_PAGE: index_debut + PLANTES_PAR_PAGE * 2]
        self._dessiner_liste_plantes(
            screen, plantes_page_droite,
            page_droite_x, y_liste_droite,
            largeur_liste, zone_hauteur_liste
        )

        self._dessiner_fleches(screen, livre_x, livre_y, livre_largeur, livre_hauteur)

        aide = self.police_petite.render("[ESC] Fermer  |  [LEFT/RIGHT] Tourner les pages", True, (160, 140, 100))
        screen.blit(aide, aide.get_rect(centerx=largeur // 2, bottom=hauteur - 8))

        self.panneau_selection.render(screen)

        if self.popup_plante:
            self.popup_plante.render(screen)
        if self.popup_confirmation:
            self.popup_confirmation.render(screen)

    def _dessiner_liste_plantes(self, screen, plantes, x, y, largeur_max, hauteur_zone):
        """
        Affiche une liste de plantes dans la zone définie, sans jamais en sortir.
        L'espacement vertical est calculé dynamiquement selon la place disponible.
        Les plantes déjà sélectionnées apparaissent grisées et barrées.
        """
        if not plantes:
            return

        # L'espacement s'adapte automatiquement à la zone disponible
        espacement_vertical = hauteur_zone // PLANTES_PAR_PAGE
        # On serre légèrement les contenus internes si l'espace est réduit
        hauteur_ligne_sci   = min(16, espacement_vertical // 5)
        hauteur_symptomes   = min(14, espacement_vertical // 6)

        police_badge = pygame.font.Font(None, 15)
        x = x + 12

        for index_local, plante in enumerate(plantes):
            desactivee   = self._est_plante_desactivee(plante)
            index_global = len(self.rects_plantes)
            est_survolee = (self.index_survole == index_global) and not desactivee

            y_entree    = y + index_local * espacement_vertical
            rect_entree = pygame.Rect(x, y_entree, largeur_max, espacement_vertical - 2)

            if desactivee:
                surface_nom = self.police_plante.render(plante["nom"], True, (170, 155, 130))
                screen.blit(surface_nom, (x + 20, y_entree))

                milieu_texte = y_entree + surface_nom.get_height() // 2
                pygame.draw.line(
                    screen, (170, 155, 130),
                    (x + 20, milieu_texte),
                    (x + 20 + surface_nom.get_width(), milieu_texte), 1
                )

                surface_deja = self.police_scientifique.render("(deja choisie)", True, (170, 155, 130))
                screen.blit(surface_deja, (x + 20, y_entree + 24))
            else:
                if est_survolee:
                    fond_survol = pygame.Surface((rect_entree.width, rect_entree.height), pygame.SRCALPHA)
                    fond_survol.fill((139, 90, 30, 45))
                    screen.blit(fond_survol, rect_entree.topleft)

                couleur_puce = COULEUR_OR if est_survolee else (180, 140, 70)
                pygame.draw.circle(screen, couleur_puce, (x + 8, y_entree + 12), 3)

                couleur_nom = (40, 20, 5) if est_survolee else COULEUR_ENCRE
                surface_nom = self.police_plante.render(plante["nom"], True, couleur_nom)
                screen.blit(surface_nom, (x + 20, y_entree))

                # Badge MED / STAB
                type_plante = plante.get("type", "medicinale")
                if type_plante == "medicinale":
                    couleur_badge = (100, 180, 100)
                    texte_badge   = "MED"
                else:
                    couleur_badge = (100, 150, 200)
                    texte_badge   = "STAB"

                rect_badge = pygame.Rect(x + largeur_max - 30, y_entree + 4, 32, 14)
                pygame.draw.rect(screen, couleur_badge, rect_badge, border_radius=3)
                surface_badge = police_badge.render(texte_badge, True, (255, 255, 255))
                screen.blit(surface_badge, surface_badge.get_rect(center=rect_badge.center))

                # Nom scientifique
                y_sci = y_entree + surface_nom.get_height() + 2
                surface_sci = self.police_scientifique.render(plante["nom_scientifique"], True, COULEUR_ENCRE_CLAIRE)
                screen.blit(surface_sci, (x + 20, y_sci))

                # Symptômes / propriétés (maximum 2 lignes, tronqués dans la zone)
                symptomes      = plante.get("symptomes") or plante.get("proprietes_stabilisatrices") or []
                texte_symptomes = ", ".join(symptomes)
                lignes          = decouper_texte_en_lignes(texte_symptomes, self.police_scientifique, largeur_max - 25)

                y_symp = y_sci + hauteur_ligne_sci + 2
                for i, ligne in enumerate(lignes[:2]):
                    # Ne pas dépasser la zone allouée à cette entrée
                    if y_symp + hauteur_symptomes > y_entree + espacement_vertical:
                        break
                    surface_ligne = self.police_scientifique.render(ligne, True, (140, 100, 50))
                    screen.blit(surface_ligne, (x + 20, y_symp))
                    y_symp += hauteur_symptomes

            self.rects_plantes.append((rect_entree, plante))

    def _dessiner_fleches(self, screen, livre_x, livre_y, livre_largeur, livre_hauteur):
        y_milieu = livre_y + livre_hauteur // 2

        if self.page_courante > 0:
            points_gauche = [
                (livre_x - 35, y_milieu),
                (livre_x - 15, y_milieu - 18),
                (livre_x - 15, y_milieu + 18)
            ]
            pygame.draw.polygon(screen, (190, 155, 85), points_gauche)
            pygame.draw.polygon(screen, (230, 200, 120), points_gauche, 2)

        if self.page_courante < self.nb_double_pages - 1:
            x_droite = livre_x + livre_largeur
            points_droite = [
                (x_droite + 35, y_milieu),
                (x_droite + 15, y_milieu - 18),
                (x_droite + 15, y_milieu + 18)
            ]
            pygame.draw.polygon(screen, (190, 155, 85), points_droite)
            pygame.draw.polygon(screen, (230, 200, 120), points_droite, 2)

    def _est_plante_desactivee(self, plante):
        """Une plante est grisée si elle a déjà été choisie comme première plante."""
        return (
            self.phase_selection in (1, 2)
            and self.premiere_plante is not None
            and plante["nom"] == self.premiere_plante["nom"]
        )