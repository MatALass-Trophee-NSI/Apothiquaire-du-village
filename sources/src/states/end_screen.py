#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame


class EndScreenState:
    """Écran de fin avec bilan complet"""

    def __init__(self, game, apothicaire_state):
        self.game = game
        self.apothicaire_state = apothicaire_state

        # Polices
        self.font_huge = pygame.font.Font(None, 82)
        self.font_title = pygame.font.Font(None, 56)
        self.font_text = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)

        # Récupérer les statistiques
        self.total_argent = apothicaire_state.argent
        self.total_jours = game.day_manager.jour_actuel - 1

        # Calculer les statistiques des patients
        self.stats = self.calculate_patient_stats()

        # Animation
        self.time = 0
        self.scroll_offset = 0

        # Boutons
        self.buttons = []
        self.setup_buttons()
        self.selected_button = 0
        self.hover_button = -1

    def calculate_patient_stats(self):
        """Calculer les statistiques des patients"""
        total_patients = len(self.game.patient_manager.patient_results)
        patients_gueris = 0
        patients_echec = 0

        for patient_id, result in self.game.patient_manager.patient_results.items():
            if result == "gueri":
                patients_gueris += 1
            else:
                patients_echec += 1

        taux_reussite = 0
        if total_patients > 0:
            taux_reussite = int((patients_gueris / total_patients) * 100)

        return {
            "total": total_patients,
            "gueris": patients_gueris,
            "echec": patients_echec,
            "taux_reussite": taux_reussite
        }

    def setup_buttons(self):
        """Créer les boutons"""
        w = self.game.WIDTH
        h = self.game.HEIGHT

        btn_width = 280
        btn_height = 60
        btn_y = h - 120

        # Bouton Menu
        self.buttons.append({
            "text": "Retour au Menu",
            "action": self.return_to_menu,
            "rect": pygame.Rect(w // 2 - btn_width - 20, btn_y, btn_width, btn_height)
        })

        # Bouton Quitter
        self.buttons.append({
            "text": "Quitter le Jeu",
            "action": self.quit_game,
            "rect": pygame.Rect(w // 2 + 20, btn_y, btn_width, btn_height)
        })

    def return_to_menu(self):
        """Retourner au menu principal"""
        from src.states.menu import MenuState
        self.game.change_state(MenuState(self.game))

    def quit_game(self):
        """Quitter le jeu"""
        self.game.running = False

    def handle_event(self, event):
        """Gérer les événements"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.selected_button = (self.selected_button - 1) % len(self.buttons)

            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.selected_button = (self.selected_button + 1) % len(self.buttons)

            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.buttons[self.selected_button]["action"]()

            elif event.key == pygame.K_ESCAPE:
                self.return_to_menu()

        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = pygame.mouse.get_pos()
            self.hover_button = -1
            for i, button in enumerate(self.buttons):
                if button["rect"].collidepoint(mouse_pos):
                    self.hover_button = i
                    self.selected_button = i
                    break

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                for button in self.buttons:
                    if button["rect"].collidepoint(mouse_pos):
                        button["action"]()
                        break

    def update(self, dt):
        """Mise à jour"""
        self.time += dt

    def render(self, screen):
        """Affichage"""
        w, h = screen.get_size()

        # Fond dégradé
        for i in range(h):
            progress = i / h
            color = (
                int(40 + progress * 20),
                int(30 + progress * 15),
                int(20 + progress * 10)
            )
            pygame.draw.line(screen, color, (0, i), (w, i))

        # Panneau principal
        panel_width = 700
        panel_height = 550
        panel_x = (w - panel_width) // 2
        panel_y = 50

        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(screen, (240, 230, 210), panel_rect, border_radius=20)
        pygame.draw.rect(screen, (100, 80, 60), panel_rect, 5, border_radius=20)

        y = panel_y + 40

        # Titre principal
        title = self.font_huge.render("Fin de l'Aventure", True, (80, 60, 40))
        screen.blit(title, title.get_rect(center=(w // 2, y)))

        y += 90

        # Ligne de séparation
        pygame.draw.line(screen, (150, 130, 100), (panel_x + 50, y), (panel_x + panel_width - 50, y), 3)

        y += 40

        # ARGENT TOTAL
        argent_color = (40, 130, 40)
        argent_title = self.font_title.render("Argent Total Récolté", True, (60, 50, 40))
        screen.blit(argent_title, argent_title.get_rect(center=(w // 2, y)))

        y += 50

        argent_amount = self.font_huge.render(f"{self.total_argent} ", True, argent_color)
        screen.blit(argent_amount, argent_amount.get_rect(center=(w // 2, y)))

        y += 80

        # Ligne de séparation
        pygame.draw.line(screen, (150, 130, 100), (panel_x + 50, y), (panel_x + panel_width - 50, y), 2)

        y += 30

        # STATISTIQUES
        stats_x_left = panel_x + 100
        stats_x_right = panel_x + panel_width - 100

        # Colonne gauche
        self.render_stat(screen, stats_x_left, y, "Jours passés", f"{self.total_jours}", (80, 100, 180))
        self.render_stat(screen, stats_x_left, y + 60, "Patients traités", f"{self.stats['total']}", (180, 120, 60))

        # Colonne droite
        self.render_stat(screen, stats_x_right, y, "Patients guéris", f"{self.stats['gueris']}", (60, 150, 60))
        self.render_stat(screen, stats_x_right, y + 60, "Taux de réussite", f"{self.stats['taux_reussite']}%",
                         (150, 80, 150))

        y += 140

        # Message de félicitations
        if self.stats['taux_reussite'] >= 80:
            message = "Excellent travail ! Tu es un apothicaire accompli !"
            msg_color = (40, 120, 40)
        elif self.stats['taux_reussite'] >= 50:
            message = "Bon travail ! Continue à perfectionner ton art."
            msg_color = (120, 100, 40)
        else:
            message = "Le chemin de l'apothicaire est long. Persévère !"
            msg_color = (120, 80, 40)

        msg = self.font_text.render(message, True, msg_color)
        screen.blit(msg, msg.get_rect(center=(w // 2, y)))

        # Boutons
        for i, button in enumerate(self.buttons):
            self.render_button(screen, button, i)

    def render_stat(self, screen, x, y, label, value, color):
        """Afficher une statistique"""
        # Label
        label_surf = self.font_small.render(label, True, (80, 70, 60))
        screen.blit(label_surf, label_surf.get_rect(center=(x, y)))

        # Valeur
        value_surf = self.font_text.render(value, True, color)
        screen.blit(value_surf, value_surf.get_rect(center=(x, y + 28)))

    def render_button(self, screen, button, index):
        """Afficher un bouton"""
        is_selected = index == self.selected_button
        is_hovered = index == self.hover_button
        rect = button["rect"]

        # Effet highlight
        if is_selected or is_hovered:
            highlight = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
            highlight.fill((255, 215, 0, 100))
            screen.blit(highlight, (rect.x - 4, rect.y - 4))

        # Fond du bouton
        btn_color = (120, 90, 60) if is_selected or is_hovered else (100, 75, 50)
        pygame.draw.rect(screen, btn_color, rect, border_radius=10)

        # Bordure
        border_color = (255, 220, 100) if is_selected or is_hovered else (150, 120, 90)
        pygame.draw.rect(screen, border_color, rect, 4, border_radius=10)

        # Texte
        text_color = (255, 240, 200) if is_selected or is_hovered else (230, 220, 200)
        text = self.font_text.render(button["text"], True, text_color)
        screen.blit(text, text.get_rect(center=rect.center))