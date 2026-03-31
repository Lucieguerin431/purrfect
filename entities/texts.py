import pygame


class HiddenText:
    """Texte in-game qui s'affiche progressivement selon un seuil de contraste."""

    def __init__(self, x, y, texte, seuil=0, couleur=(200, 200, 200)):
        self.x      = x
        self.y      = y
        self.texte  = texte
        self.seuil  = seuil
        self.couleur = couleur
        self._police = pygame.font.SysFont("monospace", 17, bold=True)

    def dessiner(self, surface, contraste):
        diff = contraste - self.seuil
        if diff < 0:
            return
        alpha = min(255, int(255 * diff / 20)) if diff < 20 else 255
        s = self._police.render(self.texte, True, self.couleur)
        s.set_alpha(alpha)
        surface.blit(s, (self.x - s.get_width() // 2, self.y))
