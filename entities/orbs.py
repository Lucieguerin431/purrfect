import pygame
import math
from config import JAUNE, BLANC, CYAN


class ContrastOrb:
    """Orbe collectible du niveau 1. Bobbing, puis explosion à la collecte."""

    RAYON = 14

    def __init__(self, x, y):
        self.x_base = float(x)
        self.y_base = float(y)
        self.x      = float(x)
        self.y      = float(y)
        self.phase  = 0.0
        self.collecte     = False
        self.timer_anim   = 0
        self.rayon_anim   = self.RAYON
        self.alpha_anim   = 255
        # Surface pré-rendue
        d = self.RAYON * 2 + 4
        self.surf = pygame.Surface((d, d), pygame.SRCALPHA)
        self._rendre()

    def _rendre(self):
        d = self.RAYON * 2 + 4
        self.surf.fill((0, 0, 0, 0))
        cx, cy = d // 2, d // 2
        pygame.draw.circle(self.surf, JAUNE, (cx, cy), self.RAYON)
        pygame.draw.circle(self.surf, BLANC, (cx, cy), self.RAYON, 2)
        pygame.draw.circle(self.surf, (255, 255, 200), (cx - 4, cy - 4), 4)

    def rect_collision(self):
        return pygame.Rect(int(self.x) - self.RAYON, int(self.y) - self.RAYON,
                           self.RAYON * 2, self.RAYON * 2)

    def collecter(self):
        self.collecte   = True
        self.timer_anim = 22

    def update(self, dt_ms):
        if not self.collecte:
            self.phase += dt_ms * 0.003
            self.y = self.y_base + math.sin(self.phase) * 5
        else:
            if self.timer_anim > 0:
                self.timer_anim -= 1
                t = 1.0 - self.timer_anim / 22.0
                self.rayon_anim = int(self.RAYON + t * 20)
                self.alpha_anim = int(255 * (1.0 - t))

    def dessiner(self, surface):
        if self.collecte:
            if self.timer_anim > 0:
                s = pygame.Surface((self.rayon_anim*2+4, self.rayon_anim*2+4), pygame.SRCALPHA)
                pygame.draw.circle(s, (*JAUNE, self.alpha_anim),
                                   (self.rayon_anim+2, self.rayon_anim+2), self.rayon_anim, 3)
                surface.blit(s, (int(self.x) - self.rayon_anim - 2,
                                 int(self.y) - self.rayon_anim - 2))
        else:
            d = self.RAYON * 2 + 4
            surface.blit(self.surf, (int(self.x) - d//2, int(self.y) - d//2))
