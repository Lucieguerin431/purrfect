"""
Tous les objets interactibles (touches [E] ou automatiques).
Base : Interactible — sous-classes : Button, InconsistentButton,
       ChaosDoor, ConsistentDoor, FeedbackLever, FittsTarget.
"""
import pygame
import math
import random
from config import (BLANC, NOIR, ROUGE, VERT_VIF, JAUNE, BLEU_CIEL, GRIS_FONCE,
                    ROSE_N4, ORANGE_N3)


# ── Classe de base ───────────────────────────────────────────────────────────

class Interactible:
    """
    Objet activable.
    Fournit est_proche(joueur) et interagir() à surcharger.
    """
    RAYON_INTERACTION = 70   # px, zone de détection autour du centre

    def est_proche(self, joueur):
        cx = self.rect.centerx
        cy = self.rect.centery
        zone = pygame.Rect(cx - self.RAYON_INTERACTION, cy - self.RAYON_INTERACTION,
                           self.RAYON_INTERACTION * 2, self.RAYON_INTERACTION * 2)
        return zone.colliderect(joueur.rect)

    def interagir(self):
        """Retourne True si l'interaction réussit."""
        return False


# ── Niveau 2 — Bouton ────────────────────────────────────────────────────────

class Button(Interactible):
    """
    Bouton interactible.
    est_vrai=True  → plat, sobre → ouvre le passage
    est_vrai=False → 3D flashy ou lien (design="lien")
    """

    RAYON_INTERACTION = 90

    def __init__(self, x, y, est_vrai, label="", design="normal"):
        self.cx       = x
        self.cy       = y
        self.est_vrai = est_vrai
        self.label    = label
        self.design   = design
        self.active   = False
        self.larg     = 90 if est_vrai else 110
        self.haut     = 36 if est_vrai else 42
        self.rect     = pygame.Rect(x - self.larg // 2, y - self.haut // 2, self.larg, self.haut)
        # Animations
        self.shake_t    = 0
        self.erreur_t   = 0
        self.succes_glow = 0
        self.pulse_t    = 0.0

    def est_proche(self, joueur):
        zone = self.rect.inflate(80, 80)
        return zone.colliderect(joueur.rect)

    def interagir(self):
        """Tente d'activer le bouton. Retourne True si c'est le vrai."""
        if self.est_vrai and not self.active:
            self.active     = True
            self.succes_glow = 40
            return True
        if not self.est_vrai:
            self.shake_t  = 18
            self.erreur_t = 30
        return False

    # Alias pour compatibilité
    def appuyer(self):
        return self.interagir()

    def update(self, dt_ms):
        if self.shake_t  > 0: self.shake_t  -= 1
        if self.erreur_t > 0: self.erreur_t -= 1
        if self.succes_glow > 0: self.succes_glow -= 1
        self.pulse_t += dt_ms * 0.003

    def dessiner(self, surface):
        sx = int(math.sin(self.shake_t * 1.4) * 4) if self.shake_t > 0 else 0
        if self.est_vrai:
            self._dessiner_vrai(surface, sx)
        elif self.design == "lien":
            self._dessiner_lien(surface, sx)
        else:
            self._dessiner_faux(surface, sx)

    def _dessiner_vrai(self, surface, sx):
        r = pygame.Rect(self.rect.x + sx, self.rect.y, self.larg, self.haut)
        glow = int(self.succes_glow * 5)
        c = (min(255, 60 + glow), min(255, 200 + glow), min(255, 80 + glow))
        pygame.draw.rect(surface, c, r, border_radius=4)
        pygame.draw.rect(surface, BLANC, r, 2, border_radius=4)
        pygame.draw.line(surface, (min(255, c[0]+40), min(255, c[1]+40), min(255, c[2]+40)),
                         (r.x+3, r.y+2), (r.right-4, r.y+2), 1)
        pf = pygame.font.SysFont("monospace", 13, bold=True)
        lbl = pf.render(self.label or "Ouvrir", True, NOIR)
        surface.blit(lbl, (r.centerx - lbl.get_width()//2, r.centery - lbl.get_height()//2))
        if not self.active:
            pf2 = pygame.font.SysFont("monospace", 10)
            hint = pf2.render("[E]", True, (200, 230, 200))
            surface.blit(hint, (r.centerx - hint.get_width()//2, r.y - 14))

    def _dessiner_faux(self, surface, sx):
        pulse = math.sin(self.pulse_t) * 0.2 + 0.8
        c = (min(255, int(220 * pulse)), min(255, int(80 * pulse)), 20)
        r = pygame.Rect(self.rect.x + sx, self.rect.y, self.larg, self.haut)
        # Ombre 3D
        shadow = r.move(3, 4)
        pygame.draw.rect(surface, (80, 20, 0), shadow, border_radius=6)
        pygame.draw.rect(surface, c, r, border_radius=6)
        # Reflet
        pygame.draw.line(surface, (255, 200, 120),
                         (r.x+5, r.y+4), (r.right-6, r.y+4), 2)
        pygame.draw.rect(surface, (255, 255, 80), r, 2, border_radius=6)
        pf = pygame.font.SysFont("monospace", 12, bold=True)
        lbl = pf.render(self.label or "CLIQUE!", True, BLANC)
        surface.blit(lbl, (r.centerx - lbl.get_width()//2, r.centery - lbl.get_height()//2))
        # Badge "NEW!"
        pf2 = pygame.font.SysFont("monospace", 9, bold=True)
        badge = pf2.render("NEW!", True, BLANC)
        bx, by = r.right - badge.get_width() - 2, r.y - badge.get_height() + 2
        pygame.draw.rect(surface, ROUGE, (bx-2, by-1, badge.get_width()+4, badge.get_height()+2))
        surface.blit(badge, (bx, by))

    def _dessiner_lien(self, surface, sx):
        pf = pygame.font.SysFont("monospace", 15)
        lbl = pf.render(self.label or "Clique ici", True, BLEU_CIEL)
        lx = self.rect.x + sx
        ly = self.rect.y + self.haut // 2 - lbl.get_height() // 2
        surface.blit(lbl, (lx, ly))
        pygame.draw.line(surface, BLEU_CIEL, (lx, ly + lbl.get_height()),
                         (lx + lbl.get_width(), ly + lbl.get_height()), 1)


# ── Niveau 4 — Bouton incohérent ────────────────────────────────────────────

class InconsistentButton(Interactible):
    """Bouton qui change de forme/taille/couleur aléatoirement."""

    COULEURS   = [(220,80,80),(80,200,220),(220,180,40),(180,80,220),(80,220,100)]
    INTERVALLE = 90

    def __init__(self, x, y):
        self.x      = x
        self.y      = y
        self.active = False
        self._frame   = 0
        self._taille  = 28
        self._forme   = "carre"
        self._couleur = self.COULEURS[0]

    @property
    def rect(self):
        t = self._taille
        return pygame.Rect(self.x - t, self.y - t, t*2, t*2)

    def est_proche(self, joueur):
        return self.rect.inflate(70, 70).colliderect(joueur.rect)

    def interagir(self):
        self.active = True
        return True

    def appuyer(self):
        return self.interagir()

    def update(self, dt_ms):
        self._frame += 1
        if self._frame >= self.INTERVALLE:
            self._frame   = 0
            self._taille  = random.randint(18, 38)
            self._forme   = random.choice(["carre", "rond"])
            self._couleur = random.choice(self.COULEURS)

    def dessiner(self, surface):
        c = self._couleur
        x, y, t = self.x, self.y, self._taille
        if self._forme == "rond":
            pygame.draw.circle(surface, c, (x, y), t)
            pygame.draw.circle(surface, BLANC, (x, y), t, 2)
        else:
            pygame.draw.rect(surface, c, (x-t, y-t, t*2, t*2))
            pygame.draw.rect(surface, BLANC, (x-t, y-t, t*2, t*2), 2)
        pf = pygame.font.SysFont("monospace", 11, bold=True)
        lbl = pf.render("OK" if self.active else "?", True, BLANC)
        surface.blit(lbl, (x - lbl.get_width()//2, y - lbl.get_height()//2))


# ── Niveau 4 — Portes ────────────────────────────────────────────────────────

class ChaosDoor(pygame.sprite.Sprite, Interactible):
    """
    Porte chaotique : chaque instance a un mécanisme différent.
    Types : 'JUMP', 'WAIT', 'BUTTON'
    """

    LARG    = 16
    HAUT    = 90
    TEINTES = {"JUMP": (200, 60, 60), "WAIT": (60, 100, 200), "BUTTON": (160, 60, 200)}

    def __init__(self, x, y, type_ouverture, bouton_lie=None, timeout=0):
        pygame.sprite.Sprite.__init__(self)
        self.type_ouverture = type_ouverture
        self.bouton_lie     = bouton_lie
        self.timeout        = timeout
        self.ouverte        = False
        self.timer_wait     = 0
        self.timer_timeout  = 0
        c = self.TEINTES.get(type_ouverture, (120, 120, 120))
        from gfx import px_plateforme
        self.image = pygame.Surface((self.LARG, self.HAUT))
        px_plateforme(self.image, c)
        self.rect  = self.image.get_rect(topleft=(x, y))

    def est_solide(self):
        return not self.ouverte

    def update(self, joueur):
        if self.ouverte:
            self.rect.y -= 4   # slide vers le haut
            return

        # Timeout automatique
        if self.timeout > 0:
            self.timer_timeout += 1
            if self.timer_timeout >= self.timeout:
                self.ouverte = True
                return

        typ = self.type_ouverture
        dx  = abs(joueur.rect.centerx - self.rect.centerx)

        if typ == "JUMP":
            if dx < 90 and joueur.vel_y < -2:
                self.ouverte = True

        elif typ == "WAIT":
            # Ouverture par attente : on demande d'etre proche, au sol et quasi immobile.
            # Rendre la condition un peu plus tolérante aux petites vibrations
            # et réduire légèrement la durée requise pour ouvrir.
            if dx < 80 and joueur.au_sol and abs(joueur.vel_x) < 1.5 and abs(joueur.vel_y) < 1:
                self.timer_wait += 1
                if self.timer_wait >= 90:
                    self.ouverte = True
            else:
                self.timer_wait = 0

        elif typ == "BUTTON":
            if self.bouton_lie and self.bouton_lie.active:
                self.ouverte = True

    def dessiner_hint(self, surface):
        """Bulle d'indice au-dessus de la porte."""
        if self.ouverte:
            return
        pf = pygame.font.SysFont("monospace", 10, bold=True)
        textes = {"JUMP": "SAUTE?", "WAIT": "ATTENDS?", "BUTTON": "BOUTON?"}
        lbl = pf.render(textes.get(self.type_ouverture, "?"), True, BLANC)
        bx  = self.rect.centerx - lbl.get_width() // 2 - 4
        by  = self.rect.y - lbl.get_height() - 10

        bg = pygame.Surface((lbl.get_width()+8, lbl.get_height()+6), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 160))
        surface.blit(bg, (bx, by))
        surface.blit(lbl, (bx+4, by+3))

        # Barre de progression WAIT
        if self.type_ouverture == "WAIT" and self.timer_wait > 0:
            bw = lbl.get_width() + 8
            ratio = self.timer_wait / 120
            pygame.draw.rect(surface, GRIS_FONCE, (bx, by + lbl.get_height()+6, bw, 4))
            pygame.draw.rect(surface, BLEU_CIEL, (bx, by + lbl.get_height()+6, int(bw * ratio), 4))


class ConsistentDoor(pygame.sprite.Sprite, Interactible):
    """Porte cohérente : bouton [E] standardisé."""

    LARG     = 16
    HAUT     = 90
    C_PORTE  = ROSE_N4
    C_BOUTON = (200, 0, 100)

    def __init__(self, x, y, bx, by):
        pygame.sprite.Sprite.__init__(self)
        self.ouverte       = False
        self.bouton_x      = bx
        self.bouton_y      = by
        self.bouton_active = False
        self._rect_btn     = pygame.Rect(bx - 20, by - 20, 40, 40)
        from gfx import px_plateforme
        self.image = pygame.Surface((self.LARG, self.HAUT))
        px_plateforme(self.image, self.C_PORTE)
        self.rect = self.image.get_rect(topleft=(x, y))

    def est_solide(self):
        return not self.ouverte

    def est_pres_bouton(self, joueur):
        return self._rect_btn.inflate(40, 40).colliderect(joueur.rect)

    def interagir(self):
        if not self.bouton_active:
            self.bouton_active = True
            return True
        return False

    # Alias
    def appuyer_bouton(self):
        return self.interagir()

    def update(self):
        if self.bouton_active:
            self.ouverte = True
        if self.ouverte:
            self.rect.y -= 3

    def dessiner(self, surface):
        if self.rect.y > -self.HAUT:
            surface.blit(self.image, self.rect)
        # Bouton
        c  = (60, 180, 255) if not self.bouton_active else (40, 220, 100)
        pygame.draw.rect(surface, c, self._rect_btn, border_radius=4)
        pygame.draw.rect(surface, BLANC, self._rect_btn, 2, border_radius=4)
        pf = pygame.font.SysFont("monospace", 12, bold=True)
        lbl = pf.render("OK" if self.bouton_active else "E", True, BLANC)
        surface.blit(lbl, (self._rect_btn.centerx - lbl.get_width()//2,
                            self._rect_btn.centery - lbl.get_height()//2))
        # Flèche vers la porte
        if not self.bouton_active:
            pf2 = pygame.font.SysFont("monospace", 10)
            arrow = pf2.render("→ porte", True, (160, 200, 255))
            surface.blit(arrow, (self._rect_btn.right+4, self._rect_btn.centery-6))


# ── Niveau 5 — Levier ────────────────────────────────────────────────────────

class FeedbackLever(Interactible):
    """
    Levier activable [E].
    silent    : pas de feedback visuel, délai caché
    responsive : barre de progression + bras rotatif
    """

    LARG = 24
    HAUT = 36

    def __init__(self, x, y, mode, delai=120):
        self.x     = x
        self.y     = y
        self.mode  = mode
        self.delai = delai
        self.etat  = "off"   # off | loading | on
        self.timer = 0
        self.active = False
        self._rot  = 0.0
        self.rect  = pygame.Rect(x - self.LARG//2, y - self.HAUT//2, self.LARG, self.HAUT)

    def est_proche(self, joueur):
        return self.rect.inflate(70, 70).colliderect(joueur.rect)

    def interagir(self):
        if self.etat == "off":
            self.etat = "loading"
            return True
        return False

    def appuyer(self):
        return self.interagir()

    def update(self, dt_ms):
        if self.etat == "loading":
            self.timer += 1
            if self.mode == "responsive":
                target_rot = 90.0
                self._rot  = min(target_rot, self._rot + target_rot / self.delai)
            if self.timer >= self.delai:
                self.etat   = "on"
                self.active = True
                self._rot   = 90.0

    def dessiner(self, surface):
        x, y = self.x, self.y
        if self.mode == "silent":
            c = (90, 90, 95) if self.etat != "on" else (120, 200, 80)
            pygame.draw.rect(surface, c, (x-12, y-18, 24, 36), border_radius=3)
            pygame.draw.rect(surface, (150, 155, 165), (x-12, y-18, 24, 36), 2, border_radius=3)
            # Bras fixe
            bras_y = y - 18 + 8
            pygame.draw.line(surface, (60, 62, 68), (x, bras_y), (x + 10, bras_y), 3)
            pygame.draw.circle(surface, (80, 84, 92), (x + 10, bras_y), 4)
        else:
            progress = self.timer / max(1, self.delai)
            c_body   = (int(60 + 140 * progress), int(60 + 140 * progress), 60) if self.etat == "loading" else (
                        (60, 200, 80) if self.etat == "on" else (60, 70, 65))
            pygame.draw.rect(surface, c_body, (x-12, y-18, 24, 36), border_radius=3)
            pygame.draw.rect(surface, (200, 220, 200), (x-12, y-18, 24, 36), 2, border_radius=3)
            # Bras rotatif
            angle_rad = math.radians(self._rot)
            bras_len  = 12
            ex = x + int(math.cos(angle_rad) * bras_len)
            ey = (y - 18 + 8) - int(math.sin(angle_rad) * bras_len)
            pygame.draw.line(surface, (180, 220, 140), (x, y - 18 + 8), (ex, ey), 3)
            pygame.draw.circle(surface, (220, 255, 180), (ex, ey), 4)
            # Barre de progression
            if self.etat == "loading":
                bw = 24
                pygame.draw.rect(surface, (40, 50, 40), (x-12, y+20, bw, 4))
                pygame.draw.rect(surface, (80, 220, 100), (x-12, y+20, int(bw * progress), 4))
                pf = pygame.font.SysFont("monospace", 9)
                pct = pf.render(f"{int(progress*100)}%", True, (180, 255, 180))
                surface.blit(pct, (x - pct.get_width()//2, y + 26))
            # Hint [E]
            if self.etat == "off":
                pf2 = pygame.font.SysFont("monospace", 10, bold=True)
                hint = pf2.render("[E]", True, JAUNE)
                surface.blit(hint, (x - hint.get_width()//2, y - 32))


# ── Niveau 3 — Cible ─────────────────────────────────────────────────────────

class FittsTarget(Interactible):
    """
    Cible de la Loi de Fitts.
    Rayon < 14 : rouge + tremblement violent
    Rayon < 22 : orange + tremblement modéré
    Rayon ≥ 22 : vert + bob doux
    """

    def __init__(self, x, y, rayon):
        self.x_base = x
        self.y_base = y
        self.x      = float(x)
        self.y      = float(y)
        self.rayon  = rayon
        self.collecte = False
        self._sx = 0.0
        self._sy = 0.0

    @property
    def rect(self):
        return pygame.Rect(int(self.x) - self.rayon, int(self.y) - self.rayon,
                           self.rayon * 2, self.rayon * 2)

    def rect_collision(self):
        return self.rect

    def est_proche(self, joueur):
        return self.rect.colliderect(joueur.rect)

    def update(self, dt_ms):
        import math
        t = pygame.time.get_ticks() * 0.001
        if self.collecte:
            return
        if self.rayon < 14:
            self._sx = random.uniform(-9, 9)
            self._sy = random.uniform(-9, 9)
        elif self.rayon < 22:
            self._sx = random.uniform(-4, 4)
            self._sy = random.uniform(-4, 4)
        else:
            self._sx = math.sin(t * 1.5) * 2
            self._sy = math.cos(t * 1.2) * 1.5
        self.x = self.x_base + self._sx
        self.y = self.y_base + self._sy

    def dessiner(self, surface):
        if self.collecte:
            return
        if self.rayon < 14:
            c = ROUGE
        elif self.rayon < 22:
            c = ORANGE_N3
        else:
            c = (60, 200, 80)
        pygame.draw.circle(surface, c, (int(self.x), int(self.y)), self.rayon)
        pygame.draw.circle(surface, BLANC, (int(self.x), int(self.y)), self.rayon, 2)
        # Croix centrale
        cx, cy = int(self.x), int(self.y)
        pygame.draw.line(surface, BLANC, (cx-4, cy), (cx+4, cy), 1)
        pygame.draw.line(surface, BLANC, (cx, cy-4), (cx, cy+4), 1)
