#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame


class MinigameSequenceState:
    """
    Gere l'enchainement des mini-jeux pour une plante medicinale et une stabilisatrice.
    On enchaine les deux preparations puis le melange, et on calcule le resultat final.
    """

    def __init__(self, game, apothicaire_state, med, stab, patient):
        self.game = game
        self.apothicaire_state = apothicaire_state
        self.med = med
        self.stab = stab
        self.patient = patient

        # On commence a l'etape 0 (plante medicinale)
        self.current_step = 0
        self.results = []
        self.active_minigame = None

        # On attend le premier frame pour lancer le premier jeu
        self.ready_to_start = True

    def start_next_minigame(self):
        """Lance le prochain mini-jeu dans la sequence"""

        if self.current_step == 0:
            # Premier jeu : la plante medicinale
            self.launch_minigame(self.med)

        elif self.current_step == 1:
            # Deuxieme jeu : la plante stabilisatrice
            self.launch_minigame(self.stab)

        elif self.current_step == 2:
            # Troisieme jeu : le melange des deux
            from src.states.minigame_melange import MinigameMelangeState
            self.active_minigame = MinigameMelangeState(
                self.game,
                None,
                self.med,
                self.stab,
                self.on_minigame_complete
            )

        else:
            # Plus de jeux, on evalue le resultat
            self.evaluate_remedy()

    def launch_minigame(self, plante):
        """Choisit et lance le bon type de mini-jeu selon la plante"""
        minigame_type = plante.get("mini_jeu", "bouillir")

        if minigame_type == "bouillir":
            from src.states.minigame_bouillir import MinigameBouillirState
            self.active_minigame = MinigameBouillirState(
                self.game, None, plante, self.on_minigame_complete
            )

        elif minigame_type == "ecraser":
            from src.states.minigame_ecraser import MinigameEcraserState
            self.active_minigame = MinigameEcraserState(
                self.game, None, plante, self.on_minigame_complete
            )

        elif minigame_type == "doser":
            from src.states.minigame_doser import MinigameDoserState
            self.active_minigame = MinigameDoserState(
                self.game, None, plante, self.on_minigame_complete
            )

        elif minigame_type == "trier":
            from src.states.minigame_trier import MinigameTrierState
            self.active_minigame = MinigameTrierState(
                self.game, None, plante, self.on_minigame_complete
            )

        elif minigame_type == "secher":
            from src.states.minigame_secher import MinigameSecherState
            self.active_minigame = MinigameSecherState(
                self.game, None, plante, self.on_minigame_complete
            )

        elif minigame_type == "petrir":
            from src.states.minigame_petrir import MinigamePetrirState
            self.active_minigame = MinigamePetrirState(
                self.game, None, plante, self.on_minigame_complete
            )

        else:
            # Par defaut on utilise le jeu de cuisson
            from src.states.minigame_bouillir import MinigameBouillirState
            self.active_minigame = MinigameBouillirState(
                self.game, None, plante, self.on_minigame_complete
            )

    def on_minigame_complete(self, success):
        """Appele quand un mini-jeu se termine"""
        self.results.append(success)
        self.current_step += 1
        self.active_minigame = None

        # On enchaine sur le prochain jeu
        self.start_next_minigame()

    def evaluate_remedy(self):
        """Calcule le resultat final du remede en fonction des mini-jeux et de la recette"""
        from src.systems.remedy_evaluator import RemedyEvaluator
        from src.states.remedy_result import RemedyResultState

        evaluation = RemedyEvaluator.evaluate(self.med, self.stab, self.patient)

        # Bonus ou malus selon la reussite des mini-jeux
        nb_success = sum(1 for r in self.results if r)
        nb_total = len(self.results)

        if nb_success == nb_total and nb_total > 0:
            # Tout reussi : on gagne une etoile
            evaluation["etoiles"] = min(3, evaluation["etoiles"] + 1)
            evaluation["message"] += " Preparation parfaite !"

        elif nb_success == 0 and nb_total > 0:
            # Tout rate : on perd une etoile
            evaluation["etoiles"] = max(0, evaluation["etoiles"] - 1)
            evaluation["message"] += " La preparation a echoue..."

        # On passe a l'ecran de resultat
        result_state = RemedyResultState(
            self.game,
            self.apothicaire_state,
            evaluation,
            self.med,
            self.stab,
            self.patient
        )
        self.game.change_state(result_state)

    def handle_event(self, event):
        if self.active_minigame:
            self.active_minigame.handle_event(event)

    def update(self, dt):
        # On lance le premier jeu au premier update
        if self.ready_to_start:
            self.ready_to_start = False
            self.start_next_minigame()

        if self.active_minigame:
            self.active_minigame.update(dt)

    def render(self, screen):
        if self.active_minigame:
            self.active_minigame.render(screen)
        else:
            # Ecran de transition (rarement visible)
            screen.fill((0, 0, 0))

            font = pygame.font.Font(None, 36)
            text = font.render("Preparation du remede...", True, (220, 180, 140))
            screen.blit(text, text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2)))