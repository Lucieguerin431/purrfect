import pygame
import math
from config import VERT_PORTAIL, BLANC, LARGEUR, HAUTEUR


class ExitPortal:
    """Portail de sortie : invisible, puis bleu pâle, puis vert pulsant à 100%."""

    LARG  = 64
    HAUT  = 84

    def __init__(self, x, y):
        self.x   = x
        self.y   = y
        self.rect = pygame.Rect(x, y, self.LARG, self.HAUT)
        self.t   = 0.0

    def update(self, dt_ms):
        self.t += dt_ms * 0.004

    def tester_collision(self, joueur, valeur):
        return valeur >= 100 and self.rect.colliderect(joueur.rect)

    def dessiner(self, surface, valeur):
        if valeur < 60:
            return

        pulse  = math.sin(self.t) * 0.35 + 0.65
        ratio  = min(1.0, (valeur - 60) / 40)   # 0..1 entre 60% et 100%

        if valeur >= 100:
            base_a = int(160 + 80 * pulse)
            c = (
                int(VERT_PORTAIL[0] * pulse),
                int(VERT_PORTAIL[1] * pulse),
                int(VERT_PORTAIL[2] * pulse),
            )
        else:
            base_a = int(80 * ratio)
            c = (60, 80, 200)

        surf = pygame.Surface((self.LARG, self.HAUT), pygame.SRCALPHA)
        surf.fill((*c, min(180, base_a)))

        # Scan-lines
        for sy in range(0, self.HAUT, 4):
            pygame.draw.line(surf, (*c, min(40, base_a // 2)), (0, sy), (self.LARG - 1, sy), 1)

        # Bordure
        pygame.draw.rect(surf, (*c, min(255, base_a + 60)), (0, 0, self.LARG, self.HAUT), 2)

        # Coins
        corner = 6
        for cx2, cy2 in [(0,0),(self.LARG-corner,0),(0,self.HAUT-corner),(self.LARG-corner,self.HAUT-corner)]:
            pygame.draw.rect(surf, BLANC, (cx2, cy2, corner, 2))
            pygame.draw.rect(surf, BLANC, (cx2, cy2, 2, corner))

        surface.blit(surf, (self.x, self.y))

        # Label "SORTIE"
        pf = pygame.font.SysFont("monospace", 11, bold=True)
        lbl = pf.render("SORTIE", True, BLANC)
        lbl.set_alpha(min(255, base_a + 40))
        surface.blit(lbl, (self.x + self.LARG // 2 - lbl.get_width() // 2,
                            self.y + self.HAUT // 2 - lbl.get_height() // 2))
