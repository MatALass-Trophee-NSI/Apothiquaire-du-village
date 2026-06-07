#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel

import pygame


class DayTransitionState:
    """POP UP DE TRANSITION ENTRE LES JOURS"""

    def __init__(self, game, previous_state, jour_termine, nouveau_jour, argent_gagne):
        self.game = game
        self.previous_state = previous_state
        self.jour_termine = jour_termine
        self.nouveau_jour = nouveau_jour
        self.argent_gagne = argent_gagne

        # Polices
        self.font_huge = pygame.font.SysFont("georgia", 80, bold=True)
        self.font_title = pygame.font.SysFont("georgia", 52, bold=True)
        self.font_text = pygame.font.SysFont("verdana", 36)
        self.font_small = pygame.font.SysFont("verdana", 20, italic=True)

        # Animation
        self.time = 0
        self.alpha = 0
        self.phase = "fade_in"

        # Durées
        self.fade_in_duration = 0.5
        self.display_duration = 3.0
        self.fade_out_duration = 0.5

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.skip_to_next()

    def skip_to_next(self):
        self.game.change_state(self.previous_state)

    def update(self, dt):
        self.time += dt
        if self.phase == "fade_in":
            self.alpha = min(255, (self.time / self.fade_in_duration) * 255)
            if self.time >= self.fade_in_duration:
                self.time = 0
                self.phase = "display"
        elif self.phase == "display":
            if self.time >= self.display_duration:
                self.time = 0
                self.phase = "fade_out"
        elif self.phase == "fade_out":
            self.alpha = max(0, 255 - (self.time / self.fade_out_duration) * 255)
            if self.time >= self.fade_out_duration:
                self.skip_to_next()

    def render(self, screen):
        w, h = screen.get_size()


        screen.fill((15, 12, 25))

        # Surface principale pour la gestion de l'alpha global
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        current_alpha = int(self.alpha)


        panel_w, panel_h = 640, 420
        px, py = (w - panel_w) // 2, (h - panel_h) // 2
        panel_rect = pygame.Rect(px, py, panel_w, panel_h)


        shadow_rect = panel_rect.copy()
        shadow_rect.move_ip(8, 8)
        pygame.draw.rect(overlay, (0, 0, 0, min(current_alpha, 120)), shadow_rect, border_radius=20)

        pygame.draw.rect(overlay, (245, 235, 215, current_alpha), panel_rect, border_radius=20)

        pygame.draw.rect(overlay, (80, 60, 40, current_alpha), panel_rect, 6, border_radius=20)
        inner_rect = panel_rect.inflate(-12, -12)
        pygame.draw.rect(overlay, (210, 190, 160, current_alpha), inner_rect, 2, border_radius=15)


        center_x = w // 2

        title_surf = self.font_title.render(f"Jour {self.jour_termine} Terminé", True, (60, 45, 30))
        title_rect = title_surf.get_rect(center=(center_x, py + 60))

        # Argent gagné
        money_str = f"Revenus : +{self.argent_gagne} G"
        money_surf = self.font_text.render(money_str, True, (34, 110, 50))
        money_rect = money_surf.get_rect(center=(center_x, py + 150))

        # Ligne décorative
        line_y = py + 210
        pygame.draw.line(overlay, (180, 160, 130, current_alpha), (px + 80, line_y), (px + panel_w - 80, line_y), 3)

        # Nouveau jour
        new_day_surf = self.font_huge.render(f"JOUR {self.nouveau_jour}", True, (200, 100, 40))
        new_day_rect = new_day_surf.get_rect(center=(center_x, py + 290))

        if self.phase == "display":
            pulse = (pygame.time.get_ticks() // 500) % 2
            inst_alpha = current_alpha if pulse else current_alpha // 2
            inst_surf = self.font_small.render("- Appuyez sur [ESPACE] -", True, (100, 80, 70))
            inst_surf.set_alpha(inst_alpha)
            overlay.blit(inst_surf, inst_surf.get_rect(center=(center_x, py + 380)))

        for surf, rect in [(title_surf, title_rect), (money_surf, money_rect), (new_day_surf, new_day_rect)]:
            surf.set_alpha(current_alpha)
            overlay.blit(surf, rect)

        screen.blit(overlay, (0, 0))