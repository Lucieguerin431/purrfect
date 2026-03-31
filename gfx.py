"""
Utilitaires graphiques partagés :
 - px_plateforme : texture pixel art sur une surface
 - Paws          : chargement et dessin du filigrane de patte
"""
import pygame
from config import ASSETS

# ── Filigrane "patte" ───────────────────────────────────────────────────────
PAWS = {}

def charger_paws():
    """Charge les images de pattes (silencieux si fichier absent)."""
    mapping = {
        "n1": ASSETS["paw_n1"],
        "n2": ASSETS["paw_n2"],
        "n3": ASSETS["paw_n3"],
        "n4": ASSETS["paw_n4"],
        "n5": ASSETS["paw_n5"],
    }
    for key, chemin in mapping.items():
        try:
            PAWS[key] = pygame.image.load(chemin).convert_alpha()
        except Exception:
            pass


def dessiner_paw(surface, key):
    """Blit PAWS[key] centré en filigrane (alpha 35)."""
    if key not in PAWS:
        return
    img = PAWS[key].copy()
    img.set_alpha(35)
    lw, lh = surface.get_size()
    iw, ih = img.get_size()
    surface.blit(img, (lw // 2 - iw // 2, lh // 2 - ih // 2))


# ── Texture pixel art plateforme ────────────────────────────────────────────
def px_plateforme(surf, couleur, alpha=255):
    """
    Dessine une texture pixel art sur surf (normale ou SRCALPHA).
    - Remplissage de base
    - Joints verticaux tous les 16px
    - Joints horizontaux si h >= 14 (briques)
    - Highlight en haut + ombre double en bas
    """
    w, h = surf.get_size()
    r, g, b = couleur[:3]
    srcalpha = bool(surf.get_flags() & pygame.SRCALPHA)

    if srcalpha:
        surf.fill((0, 0, 0, 0))
        pygame.draw.rect(surf, (r, g, b, alpha), (0, 0, w, h))
    else:
        surf.fill((r, g, b))

    gr, gg, gb = max(0, r - 28), max(0, g - 28), max(0, b - 28)
    gc = (gr, gg, gb, alpha) if srcalpha else (gr, gg, gb)
    for gx in range(16, w, 16):
        pygame.draw.line(surf, gc, (gx, 2), (gx, h - 2), 1)

    if h >= 14:
        for gy in range(8, h - 2, 16):
            pygame.draw.line(surf, gc, (1, gy), (w - 2, gy), 1)

    lr, lg, lb = min(255, r + 60), min(255, g + 60), min(255, b + 60)
    hi = (lr, lg, lb, min(255, alpha + 50)) if srcalpha else (lr, lg, lb)
    pygame.draw.line(surf, hi, (0, 0), (w - 1, 0), 2)

    sh1 = (max(0, r - 55), max(0, g - 55), max(0, b - 55))
    sh2 = (max(0, r - 30), max(0, g - 30), max(0, b - 30))
    if srcalpha:
        sh1 = (*sh1, alpha)
        sh2 = (*sh2, alpha)
    pygame.draw.line(surf, sh1, (0, h - 1), (w - 1, h - 1), 1)
    if h > 4:
        pygame.draw.line(surf, sh2, (0, h - 2), (w - 1, h - 2), 1)
