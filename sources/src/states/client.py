# Projet : L'apothicaire du village
# Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import os
from src.utils import get_image_path


class ClientState:
    """
    C'est la fenetre on on discute avec le client
    On s'est insipiré d'un style facon "Visual novel"
    """

    def __init__(self, game, apothicaire_state, patient=None):
        self.game = game
        self.apothicaire_state = apothicaire_state


        if patient:
            self.patient = patient
        else:
            self.patient = self.game.patient_manager.get_current_patient()

        if self.patient is None:
            self.game.change_state(apothicaire_state)
            return

        self.charger_fond()
        self.charger_boite_dialogue()

        self.index_dialogue = 0
        self.dialogues = [
            {"locuteur": "patient", "texte": self.patient.get("dialogue_arrivee", "...")}
        ]

        self.questions_disponibles = self.construire_questions()
        self.questions_posees = []
        self.phase = "dialogue"
        self.notes_symptomes = []
        self.ajouter_notes_initiales()

        self.portrait_patient = None
        self.charger_portrait_patient()

        self.police_nom = pygame.font.Font(None, 36)
        self.police_dialogue = pygame.font.Font(None, 24)
        self.police_option = pygame.font.Font(None, 24)
        self.police_petite = pygame.font.Font(None, 20)

        self.couleur_fond = (245, 240, 230)
        self.couleur_texte_clair = (245, 240, 230)
        self.couleur_texte_fonce = (50, 50, 50)
        self.couleur_patient = (255, 200, 100)
        self.couleur_joueur = (150, 255, 150)
        self.couleur_selectionne = (255, 215, 0)
        self.couleur_note = (150, 200, 250)

        # Vitesse de défilement du texte en caractères par frame
        self.vitesse_texte = 2
        self.caractere_courant = 0
        self.texte_complet = False
        self.option_selectionnee = 0

        self.charger_son_dialogue()

    def charger_fond(self):
        """
        Charge l'image de fond de la consultation.
        """
        try:
            chemin_fond = get_image_path("backgrounds", "fond_fleuve.png")
            fond_brut = pygame.image.load(chemin_fond).convert()
            largeur, hauteur = self.game.screen.get_size()
            self.fond = pygame.transform.scale(fond_brut, (largeur, hauteur))
        except Exception:
            self.fond = None

    def charger_boite_dialogue(self):
        """
        Charge l'image décorative de la boîte de dialogue (cadre en bois, ornements).
        Le chemin est construit depuis la racine du projet pour être indépendant du dossier courant.
        """
        dossier_states = os.path.dirname(os.path.abspath(__file__))
        dossier_src = os.path.dirname(dossier_states)
        racine_projet = os.path.dirname(dossier_src)
        chemin = os.path.join(racine_projet, "assets", "images", "ui", "box_dialogue.png")
        image = pygame.image.load(chemin).convert_alpha()
        self.image_boite_dialogue = image

    def charger_son_dialogue(self):
        """
        Charge le son de défilement du texte joué lettre par lettre.
        Si le fichier audio est absent, le jeu continue silencieusement.
        """
        pygame.mixer.init()
        try:
            self.son_dialogue = pygame.mixer.Sound(
                "assets/audio/sfx/freesound_community-bllrr-text-loop-82399.mp3"
            )
            self.son_dialogue.set_volume(0.2)
        except Exception:
            self.son_dialogue = None

    def construire_questions(self):
        """
        Transforme le dictionnaire de questions du patient en une liste exploitable.
        Chaque question est un dict avec sa clé interne.
        """
        questions = []
        if "dialogue_questions" in self.patient:
            for cle, reponse in self.patient["dialogue_questions"].items():
                questions.append({
                    "cle": cle,
                    "libelle": self._formater_libelle_question(cle),
                    "reponse": reponse
                })
        return questions

    def _formater_libelle_question(self, cle):
        """
        Convertit la clé technique d'une question en phrase lisible pour le joueur.
        Si la clé n'est pas reconnue, on génère une phrase générique à partir du nom de la clé.
        """
        libelles = {
            "depuis_quand": "Depuis quand avez-vous ces symptomes ?",
            "autres_symptomes": "Avez-vous d'autres symptomes ?",
            "intensite": "A quel point est-ce douloureux ?",
            "frequence": "A quelle frequence cela arrive-t-il ?",
            "contexte": "Dans quelles circonstances ?",
            "travail": "Parlez-moi de votre travail",
            "peur": "Qu'est-ce qui vous inquiete ?",
            "douleur": "Ou avez-vous mal ?",
            "enfants": "Parlez-moi de votre famille",
            "alimentation": "Comment mangez-vous ?",
            "savoir": "Que voulez-vous me transmettre ?",
            "foret": "Parlez-moi des plantes rares",
            "symptomes": "Decrivez-moi vos symptomes",
            "moussa": "Parlez-moi de Moussa",
            "echange": "Parlons de nos pratiques",
            "village": "Comment trouvez-vous le village ?",
            "moussa_cadeau": "Le cadeau de Moussa"
        }
        return libelles.get(cle, cle.replace("_", " ").capitalize() + " ?")

    def ajouter_notes_initiales(self):
        """
        Pré-remplit le carnet avec les symptômes déclarés à l'arrivée du patient.
        Ces notes sont visibles dès l'ouverture du carnet, avant même de poser des questions.
        """
        if "symptomes" in self.patient:
            for symptome in self.patient["symptomes"]:
                self.notes_symptomes.append(symptome.replace("_", " ").capitalize())

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.phase == "dialogue":
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if self.texte_complet:
                        self.passer_au_dialogue_suivant()
                    else:
                        # Afficher immédiatement tout le texte si le joueur est impatient
                        self.caractere_courant = len(self.dialogues[self.index_dialogue]["texte"])
                        self.texte_complet = True

            elif self.phase == "questions":
                questions_actives = self._questions_non_posees()
                nb_options = len(questions_actives) + 2  # +2 pour grimoire et renvoyer

                if event.key == pygame.K_DOWN:
                    self.option_selectionnee = (self.option_selectionnee + 1) % nb_options
                elif event.key == pygame.K_UP:
                    self.option_selectionnee = (self.option_selectionnee - 1) % nb_options
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.valider_option_selectionnee()
                elif event.key == pygame.K_ESCAPE:
                    self.game.change_state(self.apothicaire_state)

    def _questions_non_posees(self):
        """Filtre les questions déjà posées pour n'afficher que celles qui restent disponibles."""
        return [q for q in self.questions_disponibles if q["cle"] not in self.questions_posees]

    def passer_au_dialogue_suivant(self):
        """Avance dans la liste de dialogues. Quand tous sont lus, on passe aux questions."""
        self.index_dialogue += 1
        self.caractere_courant = 0
        self.texte_complet = False
        if self.index_dialogue >= len(self.dialogues):
            self.phase = "questions"

    def valider_option_selectionnee(self):
        """
        Exécute l'action correspondant à l'option sélectionnée dans le menu.
        Les n premières options sont des questions, puis grimoire, puis renvoyer.
        """
        questions_actives = self._questions_non_posees()
        nb_questions = len(questions_actives)

        if self.option_selectionnee < nb_questions:
            self.poser_question(questions_actives[self.option_selectionnee])
        elif self.option_selectionnee == nb_questions:
            self.consulter_grimoire()
        elif self.option_selectionnee == nb_questions + 1:
            self.renvoyer_patient()

    def poser_question(self, question):
        """
        Injecte la question du joueur et la réponse du patient dans la file de dialogues,.
        """
        self.questions_posees.append(question["cle"])
        self.dialogues.append({"locuteur": "vous", "texte": question["libelle"]})
        self.dialogues.append({"locuteur": "patient", "texte": question["reponse"]})

        # On saute directement à la question qu'on vient de poser
        self.phase = "dialogue"
        self.index_dialogue = len(self.dialogues) - 2
        self.caractere_courant = 0
        self.texte_complet = False
        self.option_selectionnee = 0

    def consulter_grimoire(self):
        """Ouvre le grimoire en gardant le patient actif pour revenir à la consultation."""
        from src.states.grimoire import GrimoireState
        self.game.change_state(GrimoireState(self.game, self, patient=self.patient))

    def renvoyer_patient(self):
        identifiant_patient = self.patient.get("id")

        self.game.patient_manager.record_result(identifiant_patient, "echec")
        self.game.day_manager.patient_traite(identifiant_patient)
        self.game.save_manager.save_game(self.game)

        self.game.change_state(self.apothicaire_state)
        self.apothicaire_state.verifier_fin_journee()

    def update(self, dt):
        """
        Fait défiler le texte comme dans un visual novel.
        """
        if self.phase == "dialogue":
            if self.index_dialogue < len(self.dialogues):
                if not self.texte_complet:
                    index_avant = int(self.caractere_courant)
                    self.caractere_courant += self.vitesse_texte
                    texte_complet = self.dialogues[self.index_dialogue]["texte"]
                    index_apres = int(self.caractere_courant)

                    # On déclenche le son uniquement quand un nouveau caractère apparaît
                    if index_apres > index_avant and self.son_dialogue:
                        if not pygame.mixer.Channel(0).get_busy():
                            pygame.mixer.Channel(0).play(self.son_dialogue)

                    if self.caractere_courant >= len(texte_complet):
                        self.caractere_courant = len(texte_complet)
                        self.texte_complet = True
                        if self.son_dialogue:
                            pygame.mixer.Channel(0).stop()
            else:
                self.texte_complet = True
                self.phase = "questions"

    def render(self, screen):
        if self.fond:
            screen.blit(self.fond, (0, 0))
        else:
            screen.fill(self.couleur_fond)

        self.afficher_en_tete_patient(screen)

        if self.phase == "dialogue":
            self.afficher_dialogue(screen)
        elif self.phase == "questions":
            self.afficher_questions(screen)

    def afficher_en_tete_patient(self, screen):
        """Affiche le portrait et l'identité du patient dans le coin supérieur gauche."""
        pos_x, pos_y = 30, 30

        pygame.draw.ellipse(screen, (80, 60, 45), (pos_x, pos_y, 94, 94))
        pygame.draw.ellipse(screen, (150, 130, 100), (pos_x + 2, pos_y + 2, 90, 90), 2)

        if self.portrait_patient:
            screen.blit(self.portrait_patient, (pos_x + 2, pos_y + 2))
        else:
            # Portrait générique si aucune image spécifique n'est disponible
            """
            TODO: Trouver des assets pour chaque client
            """
            pygame.draw.ellipse(screen, (220, 210, 190), (pos_x + 4, pos_y + 4, 86, 86))
            pygame.draw.circle(screen, (100, 80, 70), (pos_x + 47, pos_y + 42), 18)
            pygame.draw.ellipse(screen, (100, 80, 70), (pos_x + 30, pos_y + 62, 34, 25))

        nom_ombre = self.police_nom.render(self.patient["nom"], True, (0, 0, 0))
        screen.blit(nom_ombre, (141, pos_y + 11))
        nom_surf = self.police_nom.render(self.patient["nom"], True, self.couleur_texte_clair)
        screen.blit(nom_surf, (140, pos_y + 10))

        details = f"{self.patient['role']}, {self.patient['age']} ans"
        screen.blit(self.police_option.render(details, True, (200, 200, 200)), (140, pos_y + 50))

    def afficher_dialogue(self, screen):
        """
        Affiche la boîte de dialogue avec le texte défilant..
        """
        if self.index_dialogue >= len(self.dialogues):
            return

        dialogue = self.dialogues[self.index_dialogue]

        largeur_boite = screen.get_width()
        hauteur_boite = 250
        pos_x = (screen.get_width() - largeur_boite) // 2
        pos_y = screen.get_height() - hauteur_boite - 30

        marge_gauche = 100
        marge_droite = 100
        marge_haut = 35
        marge_bas = 40
        hauteur_ligne = 26

        boite_redim = pygame.transform.scale(self.image_boite_dialogue, (largeur_boite, hauteur_boite))
        screen.blit(boite_redim, (pos_x, pos_y))

        couleur_locuteur = (0, 0, 0) if dialogue["locuteur"] == "patient" else self.couleur_joueur
        nom_locuteur = "Patient" if dialogue["locuteur"] == "patient" else "Vous"
        screen.blit(
            self.police_option.render(nom_locuteur, True, couleur_locuteur),
            (pos_x + marge_gauche, pos_y + marge_haut)
        )

        x_texte = pos_x + marge_gauche
        y_texte = pos_y + marge_haut + 22
        largeur_texte = largeur_boite - marge_gauche - marge_droite
        hauteur_dispo = hauteur_boite - marge_haut - 22 - marge_bas
        nb_lignes_max = hauteur_dispo // hauteur_ligne

        texte_partiel = dialogue["texte"][:int(self.caractere_courant)]
        toutes_lignes = self._decouper_texte(texte_partiel, largeur_texte)
        lignes_visibles = toutes_lignes[:nb_lignes_max]

        for i, ligne in enumerate(lignes_visibles):
            screen.blit(
                self.police_dialogue.render(ligne, True, self.couleur_texte_fonce),
                (x_texte, y_texte + i * hauteur_ligne)
            )

    def afficher_questions(self, screen):
        """
        Liste les questions disponibles et les actions possibles (grimoire, renvoyer).
        La sélection clavier est mise en valeur par un chevron et la couleur dorée.
        """
        y_depart = 320
        espacement = 25

        screen.blit(self.police_dialogue.render("Que voulez-vous faire ?", True, (0, 0, 0)), (51, y_depart + 1))
        screen.blit(self.police_dialogue.render("Que voulez-vous faire ?", True, self.couleur_texte_clair),
                    (50, y_depart))

        y = y_depart + 30
        idx_option = 0

        for question in self._questions_non_posees():
            selectionne = idx_option == self.option_selectionnee
            couleur = self.couleur_selectionne if selectionne else self.couleur_texte_clair
            prefixe = "> " if selectionne else "  "
            texte = f"{prefixe}Demander : {question['libelle']}"

            screen.blit(self.police_option.render(texte, True, (0, 0, 0)), (71, y + 1))
            screen.blit(self.police_option.render(texte, True, couleur), (70, y))
            y += espacement
            idx_option += 1

        # Option : consulter le grimoire
        selectionne = idx_option == self.option_selectionnee
        couleur = self.couleur_selectionne if selectionne else self.couleur_note
        prefixe = "> " if selectionne else "  "
        texte_grimoire = f"{prefixe}[Consulter le grimoire]"
        screen.blit(self.police_option.render(texte_grimoire, True, (0, 0, 0)), (71, y + 1))
        screen.blit(self.police_option.render(texte_grimoire, True, couleur), (70, y))
        y += espacement
        idx_option += 1

        # Option : renvoyer le patient sans soin
        selectionne = idx_option == self.option_selectionnee
        couleur = self.couleur_selectionne if selectionne else (200, 200, 200)
        prefixe = "> " if selectionne else "  "
        texte_renvoyer = f"{prefixe}[Renvoyer le patient sans traitement]"
        screen.blit(self.police_option.render(texte_renvoyer, True, (0, 0, 0)), (71, y + 1))
        screen.blit(self.police_option.render(texte_renvoyer, True, couleur), (70, y))

        rappel = self.police_petite.render(
            "[UP/DOWN] Naviguer | [ENTREE] Selectionner | [ESC] Retour echoppe",
            True, (200, 200, 200)
        )
        screen.blit(rappel, (50, screen.get_height() - 40))

    def _decouper_texte(self, texte, largeur_max_pixels):
        """
        Découpe un texte en lignes qui tiennent dans la largeur donnée en pixels.
        Le découpage se fait mot par mot pour ne jamais couper un mot en deux.
        """
        mots = texte.split()
        lignes = []
        ligne_courante = ""

        for mot in mots:
            ligne_test = ligne_courante + mot + " "
            if self.police_dialogue.render(ligne_test, True, (0, 0, 0)).get_width() <= largeur_max_pixels:
                ligne_courante = ligne_test
            else:
                if ligne_courante:
                    lignes.append(ligne_courante.strip())
                    ligne_courante = mot + " "
                else:
                    lignes.append(mot)
                    ligne_courante = ""

        if ligne_courante:
            lignes.append(ligne_courante.strip())

        return lignes

    def charger_portrait_patient(self):
        """Portrait non implémenté pour l'instant
         TODO: Faire des assets pour une future version."""
        self.portrait_patient = None