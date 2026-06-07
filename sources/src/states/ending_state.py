#Projet : L'apothicaire du village
#Auteurs : Ligman, Zihna, Rudy, Ezechiel
import pygame
import json
import os
import math
import random



FINS_DATA = {
    "seuils": {
        "total_pieces_max": 575,
        "bonne_fin": {"minimum": 288},
        "fin_moyenne": {"minimum": 192, "maximum": 287},
        "mauvaise_fin": {"maximum": 191}
    }
}


def get_ending_id(argent):
    """Retourne l'identifiant de la fin selon l'argent récolté."""
    if argent >= 288:
        return "bonne_fin"
    elif argent >= 192:
        return "fin_moyenne"
    else:
        return "mauvaise_fin"


def load_fins():
    """Charge le fichier fins.json, ou retourne None si introuvable."""
    candidates = []
    try:
        from src.utils import get_data_path
        candidates.append(get_data_path("fins.json"))
    except Exception:
        pass

    here = os.path.dirname(os.path.abspath(__file__))
    candidates += [
        os.path.join(here, "..", "data", "fins.json"),
        os.path.join(here, "fins.json"),
        os.path.join("data", "fins.json"),
    ]

    for path in candidates:
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
    return None



# PALETTES PAR FIN

PALETTES = {
    "bonne_fin": {
        "bg_top":       (15, 25, 45),
        "bg_bottom":    (30, 50, 80),
        "text":         (240, 225, 190),
        "title":        (210, 175, 95),
        "subtitle":     (160, 200, 230),
        "accent":       (255, 215, 80),
        "particle":     (255, 230, 120),
        "overlay":      (10, 20, 40),
        "btn_normal":   (50, 100, 160),
        "btn_hover":    (80, 140, 200),
        "separator":    (120, 150, 100),
    },
    "fin_moyenne": {
        "bg_top":       (25, 20, 15),
        "bg_bottom":    (45, 35, 20),
        "text":         (230, 215, 185),
        "title":        (190, 155, 80),
        "subtitle":     (160, 140, 100),
        "accent":       (200, 170, 90),
        "particle":     (180, 155, 80),
        "overlay":      (20, 15, 10),
        "btn_normal":   (100, 80, 40),
        "btn_hover":    (140, 110, 60),
        "separator":    (110, 90, 50),
    },
    "mauvaise_fin": {
        "bg_top":       (8, 12, 8),
        "bg_bottom":    (15, 25, 15),
        "text":         (200, 210, 190),
        "title":        (140, 170, 120),
        "subtitle":     (100, 130, 100),
        "accent":       (120, 160, 100),
        "particle":     (80, 120, 70),
        "overlay":      (5, 10, 5),
        "btn_normal":   (50, 80, 50),
        "btn_hover":    (70, 110, 70),
        "separator":    (70, 100, 60),
    },
}



# PARTICULES D'AMBIANCE

class Particle:
    def __init__(self, sw, sh, color, fin_id):
        self.sw = sw
        self.sh = sh
        self.color = color
        self.fin_id = fin_id
        self.reset()

    def reset(self):
        self.x = random.uniform(0, self.sw)
        self.y = random.uniform(0, self.sh)
        self.size = random.uniform(1, 3)
        self.alpha = random.uniform(30, 150)
        self.speed_y = random.uniform(-0.3, -0.8)
        self.speed_x = random.uniform(-0.2, 0.2)
        self.life = random.uniform(0, 1)
        self.max_life = random.uniform(3, 8)

    def update(self, dt):
        self.life += dt
        if self.fin_id == "mauvaise_fin":
            self.y += abs(self.speed_y) * 0.5
            self.x += math.sin(self.life * 0.5) * 0.3
        else:
            self.y += self.speed_y
            self.x += self.speed_x

        if self.y < -5 or self.y > self.sh + 5 or self.life > self.max_life:
            self.reset()
            self.y = self.sh + 5

    def render(self, surface):
        progress = self.life / self.max_life
        alpha = int(self.alpha * (1 - abs(progress * 2 - 1)))
        alpha = max(0, min(255, alpha))
        r, g, b = self.color
        try:
            s = pygame.Surface((int(self.size * 2) + 1, int(self.size * 2) + 1), pygame.SRCALPHA)
            pygame.draw.circle(s, (r, g, b, alpha),
                               (int(self.size), int(self.size)), int(self.size))
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))
        except Exception:
            pass



class EndingState:
    """
    Écran de fin .
    """

    CHARS_PER_SEC = 28        # Vitesse d'écriture du texte
    PAUSE_BETWEEN = 1.8       # Pause après chaque séquence (sec)
    FADE_DURATION = 0.6       # Durée du fondu
    SCROLL_SPEED = 90         # Pixels/sec pour le scroll manuel

    def __init__(self, game, argent_final):
        self.game = game
        self.argent = argent_final
        self.sw, self.sh = pygame.display.get_surface().get_size()

        # Déterminer la fin
        self.fin_id = get_ending_id(argent_final)

        # Charger les données
        fins = load_fins()
        if fins:
            self.fin_data = fins["fins"][self.fin_id]
        else:
            self.fin_data = self._fallback_fin()

        self.sequences = self.fin_data["sequences"]
        self.palette = PALETTES[self.fin_id]

        # Polices
        pygame.font.init()
        self.font_titre     = pygame.font.Font(None, 58)
        self.font_saut      = pygame.font.Font(None, 28)
        self.font_titre_seq = pygame.font.Font(None, 30)
        self.font_body      = pygame.font.Font(None, 24)
        self.font_small     = pygame.font.Font(None, 20)
        self.font_btn       = pygame.font.Font(None, 26)
        self.font_argent    = pygame.font.Font(None, 22)

        # État de lecture
        self.seq_index      = -1          # -1 = intro titre
        self.phase          = "intro"     # intro | reading | pause | fadein | credits
        self.time           = 0.0
        self.char_count     = 0.0
        self.displayed_text = ""
        self.full_text      = ""
        self.text_done      = False
        self.pause_timer    = 0.0
        self.fade_alpha     = 0
        self.fade_dir       = 1           # 1=in 0=out

        # Scroll du texte affiché
        self.scroll_y       = 0
        self.target_scroll  = 0
        self.text_surf_h    = 0

        # Surfaces pré-rendues
        self._bg_surf       = None
        self._text_surf     = None
        self._dirty_text    = True

        # Bouton continuer
        btn_w, btn_h = 220, 44
        self.btn_rect = pygame.Rect(
            (self.sw - btn_w) // 2,
            self.sh - 70,
            btn_w, btn_h
        )
        self.btn_hover = False

        # Particules
        nb_parts = 40 if self.fin_id == "bonne_fin" else 25
        self.particles = [
            Particle(self.sw, self.sh, self.palette["particle"], self.fin_id)
            for _ in range(nb_parts)
        ]
        # Décaler les particules
        for p in self.particles:
            p.life = random.uniform(0, p.max_life)

        # Intro: afficher le titre quelques secondes
        self._intro_timer   = 0.0
        self._intro_dur     = 3.5
        self._title_alpha   = 0.0
        self._saut_alpha    = 0.0

        # Surface de fond pré-calculée
        self._build_bg()

 
    def _fallback_fin(self):
        labels = {
            "bonne_fin":    ("La Salle qui se lève",    [{"id": "fb", "type": "conclusion", "texte": "Vous avez triomphé.\n\nVotre savoir a changé des vies."}]),
            "fin_moyenne":  ("Les Racines Tiennent",    [{"id": "fm", "type": "conclusion", "texte": "Vous avez bien travaillé.\n\nContinuez d'ouvrir cette porte."}]),
            "mauvaise_fin": ("La Forêt des Esprits",    [{"id": "fv", "type": "conclusion", "texte": "La forêt a décidé.\n\nLes plantes attendront."}]),
        }
        titre, seqs = labels[self.fin_id]
        return {"titre": titre, "saut_temporel": "", "sequences": seqs}

   
    def _build_bg(self):
        """Construire le dégradé de fond une seule fois."""
        self._bg_surf = pygame.Surface((self.sw, self.sh))
        top = self.palette["bg_top"]
        bot = self.palette["bg_bottom"]
        for y in range(self.sh):
            t = y / self.sh
            r = int(top[0] + (bot[0] - top[0]) * t)
            g = int(top[1] + (bot[1] - top[1]) * t)
            b = int(top[2] + (bot[2] - top[2]) * t)
            pygame.draw.line(self._bg_surf, (r, g, b), (0, y), (self.sw, y))

        # Grain/texture subtile
        random.seed(42)
        grain = pygame.Surface((self.sw, self.sh), pygame.SRCALPHA)
        for _ in range(2000):
            x = random.randint(0, self.sw - 1)
            y = random.randint(0, self.sh - 1)
            a = random.randint(5, 18)
            grain.set_at((x, y), (255, 255, 255, a))
        self._bg_surf.blit(grain, (0, 0))

   
    def _wrap_text(self, text, font, max_w):
        """Découpe le texte en lignes selon la largeur max."""
        paragraphs = text.split("\n")
        lines = []
        for para in paragraphs:
            if para.strip() == "":
                lines.append("")
                continue
            words = para.split()
            current = ""
            for w in words:
                test = (current + " " + w).strip()
                if font.size(test)[0] <= max_w:
                    current = test
                else:
                    if current:
                        lines.append(current)
                    current = w
            if current:
                lines.append(current)
        return lines

   
    def _build_text_surface(self):
        """Construit la surface de texte scrollable pour la séquence courante."""
        if self.seq_index < 0 or self.seq_index >= len(self.sequences):
            return
        seq = self.sequences[self.seq_index]
        seq_type = seq.get("type", "narration")
        text = self.displayed_text

        margin_x = 80
        max_w = self.sw - margin_x * 2

        # Type label
        type_labels = {
            "narration":  None,
            "scene":      seq.get("personnage", "Scène"),
            "conclusion": "— Épilogue —",
        }

        lines = self._wrap_text(text, self.font_body, max_w)
        line_h = self.font_body.get_linesize() + 4

        total_h = 60  # padding top
        label = type_labels.get(seq_type)
        if label:
            total_h += 40

        total_h += len(lines) * line_h + 30  # padding bottom

        surf = pygame.Surface((self.sw, max(total_h, self.sh)), pygame.SRCALPHA)
        y = 30

        # Label de type
        if label:
            lbl_s = self.font_titre_seq.render(label, True, self.palette["accent"])
            surf.blit(lbl_s, lbl_s.get_rect(centerx=self.sw // 2, top=y))
            y += 38
            # Séparateur
            sep_color = self.palette["separator"]
            pygame.draw.line(surf, sep_color,
                             (margin_x + 40, y), (self.sw - margin_x - 40, y), 1)
            y += 14

        # Lignes de texte
        for line in lines:
            if line == "":
                y += line_h // 2
                continue
            color = self.palette["text"]
            # Détecter les italiques *...*
            if line.startswith("*") and line.endswith("*") and len(line) > 2:
                line = line[1:-1]
                color = self.palette["subtitle"]
            ls = self.font_body.render(line, True, color)
            surf.blit(ls, (margin_x, y))
            y += line_h

        self._text_surf = surf
        self.text_surf_h = y + 20

   
    def _advance_sequence(self):
        """Passe à la séquence suivante."""
        self.seq_index += 1
        self.scroll_y = 0
        self.target_scroll = 0
        self._dirty_text = True

        if self.seq_index >= len(self.sequences):
            self.phase = "credits"
            return

        seq = self.sequences[self.seq_index]
        self.full_text = seq.get("texte", "")
        self.char_count = 0.0
        self.displayed_text = ""
        self.text_done = False
        if self.phase != "fadein":
            self.phase = "reading"

   
    def handle_event(self, event):
        # Bouton hover
        if event.type == pygame.MOUSEMOTION:
            self.btn_hover = self.btn_rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN:
            k = event.key

            # Intro: skip
            if self.phase == "intro":
                self._intro_timer = self._intro_dur + 1
                return

            # Lecture: accélérer/skip
            if self.phase == "reading":
                if k == pygame.K_SPACE or k == pygame.K_RETURN:
                    if not self.text_done:
                        # Afficher tout d'un coup
                        self.char_count = len(self.full_text)
                        self.displayed_text = self.full_text
                        self.text_done = True
                        self._dirty_text = True
                    else:
                        self._start_next()
                elif k == pygame.K_DOWN:
                    self.target_scroll = min(
                        self.target_scroll + 80,
                        max(0, self.text_surf_h - self.sh + 120)
                    )
                elif k == pygame.K_UP:
                    self.target_scroll = max(0, self.target_scroll - 80)

            elif self.phase == "pause":
                if k in (pygame.K_SPACE, pygame.K_RETURN):
                    self._advance_sequence()

            elif self.phase == "credits":
                if k in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                    self._quit_to_menu()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.phase == "intro":
                self._intro_timer = self._intro_dur + 1
                return

            if self.btn_rect.collidepoint(event.pos):
                if self.phase == "reading":
                    if not self.text_done:
                        self.char_count = len(self.full_text)
                        self.displayed_text = self.full_text
                        self.text_done = True
                        self._dirty_text = True
                    else:
                        self._start_next()
                elif self.phase == "pause":
                    self._advance_sequence()
                elif self.phase == "credits":
                    self._quit_to_menu()

        if event.type == pygame.MOUSEWHEEL:
            self.target_scroll -= event.y * 30
            self.target_scroll = max(0, min(
                self.target_scroll,
                max(0, self.text_surf_h - self.sh + 120)
            ))

   
    def _start_next(self):
        """Lance la pause puis la séquence suivante."""
        self.phase = "pause"
        self.pause_timer = 0.0

   
    def _quit_to_menu(self):
        """Retour au menu principal ou quitter."""
        try:
            from src.states.menu import MenuState
            self.game.change_state(MenuState(self.game))
        except Exception:
            pygame.quit()
            import sys
            sys.exit()

   
    def update(self, dt):
        # Particules
        for p in self.particles:
            p.update(dt)

        # Scroll smooth
        diff = self.target_scroll - self.scroll_y
        self.scroll_y += diff * min(1.0, dt * 8)

        # INTRO
        if self.phase == "intro":
            self._intro_timer += dt
            # Fade in titre
            if self._intro_timer < 1.0:
                self._title_alpha = self._intro_timer / 1.0 * 255
            elif self._intro_timer < self._intro_dur - 0.8:
                self._title_alpha = 255
                self._saut_alpha = min(255, (self._intro_timer - 1.0) / 0.5 * 255)
            else:
                # Fade out
                progress = (self._intro_timer - (self._intro_dur - 0.8)) / 0.8
                self._title_alpha = max(0, 255 - progress * 255)
                self._saut_alpha = max(0, 255 - progress * 255)

            if self._intro_timer >= self._intro_dur:
                self.phase = "fadein"
                self.fade_alpha = 255
                self._advance_sequence()
            return

        # FADEIN
        if self.phase == "fadein":
            self.fade_alpha = max(0, self.fade_alpha - int(700 * dt))
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.phase = "reading"
            return

        # READING
        if self.phase == "reading":
            if not self.text_done:
                self.char_count += self.CHARS_PER_SEC * dt
                new_count = min(int(self.char_count), len(self.full_text))
                if new_count != len(self.displayed_text):
                    self.displayed_text = self.full_text[:new_count]
                    self._dirty_text = True
                if self.char_count >= len(self.full_text):
                    self.displayed_text = self.full_text
                    self.text_done = True
                    self._dirty_text = True
            return

        # PAUSE
        if self.phase == "pause":
            self.pause_timer += dt
            if self.pause_timer >= self.PAUSE_BETWEEN:
                self._advance_sequence()
            return

   
    def render(self, screen):
        # Fond
        screen.blit(self._bg_surf, (0, 0))

        # Particules
        for p in self.particles:
            p.render(screen)

        # INTRO
        if self.phase == "intro":
            self._render_intro(screen)
            return

        # Contenu texte
        if self.phase in ("reading", "pause", "fadein"):
            self._render_sequence(screen)

        # Credits
        elif self.phase == "credits":
            self._render_credits(screen)

        # Overlay fade
        if self.fade_alpha > 0:
            ov = pygame.Surface((self.sw, self.sh))
            ov.fill(self.palette["overlay"])
            ov.set_alpha(self.fade_alpha)
            screen.blit(ov, (0, 0))

        # Vignette
        self._render_vignette(screen)

        # Barre d'infos bas d'écran
        self._render_statusbar(screen)

   
    def _render_intro(self, screen):
        """Affiche le titre de la fin en plein écran."""
        cx = self.sw // 2

        # Titre de la fin
        titre = self.fin_data.get("titre", "")
        t_surf = self.font_titre.render(titre, True, self.palette["title"])
        t_surf.set_alpha(int(self._title_alpha))
        screen.blit(t_surf, t_surf.get_rect(centerx=cx, centery=self.sh // 2 - 40))

        # Saut temporel
        saut = self.fin_data.get("saut_temporel", "")
        if saut:
            s_surf = self.font_saut.render(saut, True, self.palette["subtitle"])
            s_surf.set_alpha(int(self._saut_alpha))
            screen.blit(s_surf, s_surf.get_rect(centerx=cx, centery=self.sh // 2 + 20))

        # Ligne décorative
        if self._saut_alpha > 50:
            alpha_line = int(self._saut_alpha)
            line_surf = pygame.Surface((300, 2), pygame.SRCALPHA)
            line_surf.fill((*self.palette["accent"], alpha_line))
            screen.blit(line_surf, line_surf.get_rect(centerx=cx, centery=self.sh // 2 - 10))

        # Score en bas
        score_text = f"Pièces récoltées : {self.argent} / 575"
        sc_surf = self.font_argent.render(score_text, True, self.palette["accent"])
        sc_surf.set_alpha(int(self._saut_alpha))
        screen.blit(sc_surf, sc_surf.get_rect(centerx=cx, bottom=self.sh - 40))

   
    def _render_sequence(self, screen):
        """Affiche la séquence courante avec scroll."""
        if self._dirty_text:
            self._build_text_surface()
            self._dirty_text = False

        if self._text_surf is None:
            return

        # Surface intermédiaire pour éviter les débordements
        zone_h = self.sh - 130
        zone_surf = pygame.Surface((self.sw, zone_h), pygame.SRCALPHA)
        zone_surf.blit(self._text_surf, (0, -int(self.scroll_y)))
        screen.blit(zone_surf, (0, 40))

        # Dégradés haut/bas pour masquer le scroll
        self._render_fade_edge(screen, top=True)
        self._render_fade_edge(screen, top=False)

        # Indicateur de progression séquences
        self._render_progress(screen)

        # Bouton
        self._render_btn(screen)

        # Indicateur scroll si texte long
        if self.text_done and self.text_surf_h > self.sh - 120:
            self._render_scroll_indicator(screen)

   
    def _render_fade_edge(self, screen, top=True):
        """Dégradé de masquage en haut/bas de la zone texte."""
        h = 50
        fade = pygame.Surface((self.sw, h), pygame.SRCALPHA)
        bg = self.palette["bg_top"] if top else self.palette["bg_bottom"]
        for i in range(h):
            t = i / h
            alpha = int(255 * (1 - t)) if top else int(255 * t)
            pygame.draw.line(fade, (*bg, alpha), (0, i), (self.sw, i))
        y = 40 if top else self.sh - 130
        screen.blit(fade, (0, y))

   
    def _render_progress(self, screen):
        """Indicateur de séquence n/total."""
        total = len(self.sequences)
        current = self.seq_index + 1
        text = f"{current} / {total}"
        s = self.font_small.render(text, True, self.palette["subtitle"])
        screen.blit(s, s.get_rect(right=self.sw - 20, top=10))

        # Barre de progression
        bar_w = 120
        bar_h = 3
        bar_x = self.sw - 20 - bar_w
        bar_y = 28
        pygame.draw.rect(screen, self.palette["separator"],
                         (bar_x, bar_y, bar_w, bar_h), border_radius=2)
        fill_w = int(bar_w * current / total)
        if fill_w > 0:
            pygame.draw.rect(screen, self.palette["accent"],
                             (bar_x, bar_y, fill_w, bar_h), border_radius=2)

   
    def _render_btn(self, screen):
        """Bouton Continuer / Terminer."""
        if self.phase not in ("reading", "pause"):
            return

        if not self.text_done and self.phase == "reading":
            label = "[ Afficher tout ]"
        elif self.seq_index >= len(self.sequences) - 1:
            label = "Terminer"
        else:
            label = "Continuer"

        c = self.palette["btn_hover"] if self.btn_hover else self.palette["btn_normal"]
        pygame.draw.rect(screen, c, self.btn_rect, border_radius=6)
        pygame.draw.rect(screen, self.palette["accent"], self.btn_rect, 1, border_radius=6)
        s = self.font_btn.render(label, True, self.palette["text"])
        screen.blit(s, s.get_rect(center=self.btn_rect.center))

   
    def _render_scroll_indicator(self, screen):
        """Petites flèches de scroll."""
        if self.scroll_y < self.text_surf_h - self.sh + 120:
            pts = [(self.sw // 2 - 12, self.sh - 115),
                   (self.sw // 2 + 12, self.sh - 115),
                   (self.sw // 2, self.sh - 100)]
            t = (math.sin(pygame.time.get_ticks() * 0.003) + 1) / 2
            c = self.palette["subtitle"]
            alpha = int(100 + 120 * t)
            surf = pygame.Surface((30, 20), pygame.SRCALPHA)
            pts_local = [(p[0] - self.sw // 2 + 15, p[1] - (self.sh - 115)) for p in pts]
            pygame.draw.polygon(surf, (*c, alpha), pts_local)
            screen.blit(surf, (self.sw // 2 - 15, self.sh - 115))

   
    def _render_credits(self, screen):
        """Écran de crédits / fin."""
        cx = self.sw // 2
        cy = self.sh // 2

        # Titre de la fin
        titre = self.fin_data.get("titre", "Fin")
        t = self.font_titre.render(titre, True, self.palette["title"])
        screen.blit(t, t.get_rect(centerx=cx, centery=cy - 80))

        # Ligne déco
        pygame.draw.line(screen, self.palette["accent"],
                         (cx - 100, cy - 40), (cx + 100, cy - 40), 1)

        # Score
        score = f"Pièces récoltées : {self.argent} sur 575 possibles"
        sc = self.font_saut.render(score, True, self.palette["subtitle"])
        screen.blit(sc, sc.get_rect(centerx=cx, centery=cy - 10))

        # Commentaire selon score
        pct = self.argent / 575
        if pct >= 0.5:
            comment = "Votre savoir a traversé les frontières."
        elif pct >= 0.33:
            comment = "Les racines tiennent. L'essentiel est là."
        else:
            comment = "La forêt garde ses secrets. Les plantes attendront."
        cm = self.font_saut.render(comment, True, self.palette["text"])
        screen.blit(cm, cm.get_rect(centerx=cx, centery=cy + 30))

        # Ligne déco bas
        pygame.draw.line(screen, self.palette["separator"],
                         (cx - 80, cy + 58), (cx + 80, cy + 58), 1)

        # Bouton retour menu
        btn_w, btn_h = 260, 46
        btn_rect = pygame.Rect((self.sw - btn_w) // 2, cy + 80, btn_w, btn_h)
        c = self.palette["btn_hover"] if self.btn_hover else self.palette["btn_normal"]
        pygame.draw.rect(screen, c, btn_rect, border_radius=8)
        pygame.draw.rect(screen, self.palette["accent"], btn_rect, 1, border_radius=8)
        bs = self.font_btn.render("Retour au menu principal", True, self.palette["text"])
        screen.blit(bs, bs.get_rect(center=btn_rect.center))
        self.btn_rect = btn_rect

   
    def _render_vignette(self, screen):
        """Vignette sombre sur les bords."""
        v = pygame.Surface((self.sw, self.sh), pygame.SRCALPHA)
        cx, cy = self.sw // 2, self.sh // 2
        for r in range(min(cx, cy), 0, -1):
            ratio = r / min(cx, cy)
            alpha = int(max(0, (1 - ratio) * 80))
            if alpha > 0:
                pygame.draw.ellipse(v, (0, 0, 0, alpha),
                                    (cx - r, cy - r * self.sh // self.sw,
                                     r * 2, r * 2 * self.sh // self.sw))
        screen.blit(v, (0, 0))

   
    def _render_statusbar(self, screen):
        """Petite barre de statut en bas avec score."""
        if self.phase in ("intro", "credits"):
            return

        bar_h = 28
        bar_surf = pygame.Surface((self.sw, bar_h), pygame.SRCALPHA)
        bar_surf.fill((*self.palette["overlay"], 180))
        screen.blit(bar_surf, (0, self.sh - bar_h))

        score_t = self.font_small.render(
            f"Pièces : {self.argent}  |  {self.fin_data.get('titre', '')}",
            True, self.palette["subtitle"]
        )
        screen.blit(score_t, (15, self.sh - bar_h + 6))