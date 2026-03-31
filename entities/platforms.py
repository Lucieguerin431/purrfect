import pygame
from config import VERT_VIF, CYAN, JAUNE, ROSE, VIOLET
from gfx import px_plateforme


class Platform(pygame.sprite.Sprite):
    """Plateforme statique de base."""

    def __init__(self, x, y, largeur, hauteur, couleur=VERT_VIF):
        super().__init__()
        self.image = pygame.Surface((largeur, hauteur))
        px_plateforme(self.image, couleur)
        self.rect = self.image.get_rect(topleft=(x, y))

    def est_solide(self):
        return True


# ── Niveau 1 ────────────────────────────────────────────────────────────────

class ThresholdPlatform(Platform):
    """Plateforme qui apparaît progressivement selon le contraste courant."""

    FENETRE_FADE = 15
    COULEURS_SEUIL = {20: CYAN, 40: JAUNE, 60: ROSE, 80: VIOLET}

    def __init__(self, x, y, largeur, hauteur, seuil, couleur):
        super().__init__(x, y, largeur, hauteur, couleur)
        self.seuil  = seuil
        self.couleur = couleur
        self.larg   = largeur
        self.haut   = hauteur
        self.alpha  = 0
        self._x = x
        self._y = y
        # Recréer la surface en SRCALPHA pour gérer la transparence
        self.image = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
        px_plateforme(self.image, couleur, alpha=0)

    def update(self, contraste):
        diff = contraste - self.seuil
        if diff >= self.FENETRE_FADE:
            cible = 255
        elif diff >= 0:
            cible = int(255 * diff / self.FENETRE_FADE)
        else:
            cible = 0
        self.alpha = cible
        px_plateforme(self.image, self.couleur, alpha=self.alpha)

    def est_solide(self):
        return self.alpha > 200


# ── Niveau 2 ────────────────────────────────────────────────────────────────

class ConditionalPlatform(Platform):
    """Plateforme qui slide vers le haut et se matérialise quand son bouton est actif."""

    SLIDE = 28   # décalage initial vers le bas

    def __init__(self, x, y, largeur, hauteur, bouton, couleur=VERT_VIF):
        super().__init__(x, y + self.SLIDE, largeur, hauteur, couleur)
        self.bouton   = bouton
        self.y_cible  = y
        self.alpha    = 0
        self._surf_alpha = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
        px_plateforme(self._surf_alpha, couleur)

    def update(self):
        if self.bouton.active:
            # Slide vers le haut
            if self.rect.y > self.y_cible:
                self.rect.y = max(self.y_cible, self.rect.y - 3)
            self.alpha = min(255, self.alpha + 12)

    def est_solide(self):
        return self.bouton.active and self.alpha > 200

    def draw(self, surface):
        """Dessin avec alpha (appelé explicitement par le niveau)."""
        img = self._surf_alpha.copy()
        img.set_alpha(self.alpha)
        surface.blit(img, self.rect)


# ── Niveau 4 ────────────────────────────────────────────────────────────────

class InconsistentPlatform(Platform):
    """Plateforme qui change de couleur aléatoirement (zone chaos)."""

    COULEURS = [
        (220, 60,  60 ),
        (60,  180, 220),
        (220, 160, 40 ),
        (180, 60,  220),
        (60,  220, 100),
        (220, 120, 60 ),
    ]
    INTERVALLE = 80   # frames

    def __init__(self, x, y, largeur, hauteur):
        import random
        self._couleur = random.choice(self.COULEURS)
        super().__init__(x, y, largeur, hauteur, self._couleur)
        self._timer = 0
        self._idx   = 0

    def update(self):
        import random
        self._timer += 1
        if self._timer >= self.INTERVALLE:
            self._timer = 0
            self._couleur = random.choice(self.COULEURS)
            px_plateforme(self.image, self._couleur)


# ── Niveau 5 ────────────────────────────────────────────────────────────────

class FeedbackPlatform:
    """
    Plateforme pont liée à un FeedbackLever.
    - Silent  : apparition instantanée (téléportation)
    - Responsive : slide + fade + particules
    """

    def __init__(self, x, y, largeur, hauteur, mode, levier):
        from config import VERT_VIF
        from gfx import px_plateforme
        self.x_base  = x
        self.y_cible = y
        self.largeur = largeur
        self.hauteur = hauteur
        self.mode    = mode
        self.levier  = levier
        self.apparue = False
        self._y_actuel  = y + 30
        self._alpha     = 0
        self._particules     = []
        self._particules_done = False
        c = (65, 65, 70) if mode == "silent" else (50, 120, 70)
        self._surf = pygame.Surface((largeur, hauteur))
        px_plateforme(self._surf, c)

    @property
    def rect(self):
        return pygame.Rect(self.x_base, int(self._y_actuel), self.largeur, self.hauteur)

    def est_solide(self):
        return self.apparue and self._alpha > 180

    def update(self):
        from entities.particles import creer_particules
        if not self.levier.active:
            return
        if not self.apparue:
            self.apparue = True
            if self.mode == "silent":
                self._y_actuel = self.y_cible
                self._alpha    = 255
            # responsive : animation
        if self.mode == "responsive":
            if self._y_actuel > self.y_cible:
                self._y_actuel = max(self.y_cible, self._y_actuel - 2)
            self._alpha = min(255, self._alpha + 10)
            if not self._particules_done and self._alpha >= 255:
                self._particules = creer_particules(
                    self.x_base + self.largeur // 2, self.y_cible, nombre=8
                )
                self._particules_done = True
        # mise à jour particules
        from entities.particles import update_particules
        update_particules(self._particules)

    def dessiner(self, surface):
        from entities.particles import dessiner_particules
        img = self._surf.copy()
        img.set_alpha(self._alpha)
        surface.blit(img, (self.x_base, int(self._y_actuel)))
        dessiner_particules(surface, self._particules)
