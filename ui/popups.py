"""
Popups partagés :
 - dessiner_regle(surface, police, config)  : popup de règle de début de niveau
 - dessiner_popup_victoire(surface, police, timer, sous_titre)
 - dessiner_victoire(surface, police, frames_total)  : écran final
"""
import pygame
import math
from config import (BLANC, NOIR, JAUNE, GRIS_FONCE, GRIS_CLAIR, GRIS_MID,
                    VERT_PORTAIL, VERT_VIF, CYAN, ROSE, AMBRE,
                    LARGEUR, HAUTEUR, FPS)
from ui.hud import _dessiner_touche, _get_pf_key


def _dessiner_carte_popup(surface, cx, cy, cw, ch, couleur_accent):
    """Dessine le fond commun d'une popup (ombre + carte blanche + barre titre)."""
    pygame.draw.rect(surface, (10, 10, 20), (cx + 6, cy + 8, cw, ch))
    pygame.draw.rect(surface, (240, 243, 250), (cx, cy, cw, ch))
    pygame.draw.rect(surface, (28, 32, 50),    (cx, cy, cw, ch), 3)
    cr = max(0, couleur_accent[0] - 40)
    cg = max(0, couleur_accent[1] - 40)
    cb = max(0, couleur_accent[2] - 40)
    pygame.draw.rect(surface, (cr, cg, cb), (cx + 3, cy + 3, cw - 6, ch - 6), 1)
    barre_h = 50
    pygame.draw.rect(surface, (22, 26, 42), (cx, cy, cw, barre_h))
    pygame.draw.rect(surface, couleur_accent, (cx, cy + barre_h - 3, cw, 3))
    return barre_h


def _bouton_compris(surface, cx, cy, cw, ch, couleur):
    """Dessine le bouton '[ ESPACE ] Compris !' en bas de la popup."""
    pf = pygame.font.SysFont("monospace", 15, bold=True)
    txt = pf.render("[ ESPACE ]  Compris !", True, (22, 26, 42))
    bw = txt.get_width() + 40
    bh = txt.get_height() + 14
    bx = cx + cw // 2 - bw // 2
    by = cy + ch - bh - 16
    pygame.draw.rect(surface, couleur,        (bx, by, bw, bh))
    pygame.draw.rect(surface, (22, 26, 42), (bx, by, bw, bh), 2)
    pygame.draw.line(surface,
                     (min(255, couleur[0]+60), min(255, couleur[1]+60), min(255, couleur[2]+60)),
                     (bx, by), (bx + bw - 1, by), 1)
    surface.blit(txt, (bx + 20, by + 7))


# ── dessiner_regle ───────────────────────────────────────────────────────────

def dessiner_regle(surface, police, config):
    """
    Popup de règle de début de niveau générique.

    config : dict avec les clés :
        titre         : str  ex. "NIVEAU 1 — Contraste"
        couleur       : tuple RGB (accent)
        lignes        : list[str]
        has_interact  : bool  — si True, affiche la touche [E]
        cw, ch        : int   — taille de la carte (défaut 580x360)
    """
    pf_titre = pygame.font.SysFont("monospace", 22, bold=True)
    pf_corps = pygame.font.SysFont("monospace", 14)
    pf       = _get_pf_key()

    cw = config.get("cw", 580)
    ch = config.get("ch", 360)
    cx = LARGEUR // 2 - cw // 2
    cy = HAUTEUR // 2 - ch // 2

    # Overlay
    ov = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 170))
    surface.blit(ov, (0, 0))

    couleur  = config["couleur"]
    barre_h  = _dessiner_carte_popup(surface, cx, cy, cw, ch, couleur)

    titre_s  = pf_titre.render(config["titre"], True, couleur)
    surface.blit(titre_s, (cx + cw // 2 - titre_s.get_width() // 2, cy + 12))

    y = cy + barre_h + 22
    hl = int(pf_corps.size("X")[1] * 1.7)
    for ligne in config.get("lignes", []):
        if ligne:
            s = pf_corps.render(ligne, True, (30, 36, 52))
            surface.blit(s, (cx + cw // 2 - s.get_width() // 2, y))
        y += hl

    # Icônes touches
    has_e    = config.get("has_interact", False)
    GROUPE_W = 300 if has_e else 220
    tx       = cx + cw // 2 - GROUPE_W // 2
    ky2      = y + 10
    _dessiner_touche(surface, tx + 26, ky2,      ">", rotation=90)
    _dessiner_touche(surface, tx,      ky2 + 24, "<")
    _dessiner_touche(surface, tx + 26, ky2 + 24, ">", rotation=-90)
    _dessiner_touche(surface, tx + 52, ky2 + 24, ">")
    surface.blit(pf.render("bouger", True, (100, 108, 128)), (tx + 82, ky2 + 30))
    esp_e    = 170 if not has_e else 162
    _dessiner_touche(surface, tx + esp_e, ky2 + 24, "ESPACE", larg=62)
    surface.blit(pf.render("sauter", True, (100, 108, 128)), (tx + esp_e + 68, ky2 + 30))
    if has_e:
        _dessiner_touche(surface, tx + esp_e, ky2, "E", larg=22)
        surface.blit(pf.render("interagir", True, (100, 108, 128)), (tx + esp_e + 28, ky2 + 5))

    _bouton_compris(surface, cx, cy, cw, ch, couleur)


# ── dessiner_popup_victoire ──────────────────────────────────────────────────

def dessiner_popup_victoire(surface, police, timer, sous_titre=""):
    """
    Popup 'Niveau Terminé' (avant la carte mémo).
    timer : frames écoulées depuis la victoire (fade-in).
    """
    pf_titre = pygame.font.SysFont("monospace", 36, bold=True)
    alpha    = min(255, timer * 8)

    msg  = pf_titre.render("NIVEAU TERMINE !", True, JAUNE)
    sous = police.render(sous_titre, True, BLANC)

    fw = max(msg.get_width(), sous.get_width()) + 60
    fh = msg.get_height() + sous.get_height() + 50

    fond = pygame.Surface((fw, fh), pygame.SRCALPHA)
    fond.fill((0, 0, 0, min(210, alpha)))
    pygame.draw.rect(fond, VERT_PORTAIL, (0, 0, fw, fh), 3)
    vp_hi = (min(255, VERT_PORTAIL[0]+60), min(255, VERT_PORTAIL[1]+60),
             min(255, VERT_PORTAIL[2]+60), min(210, alpha))
    pygame.draw.line(fond, vp_hi, (0, 0), (fw - 1, 0), 2)

    fx = LARGEUR // 2 - fw // 2
    fy = HAUTEUR // 2 - fh // 2

    fond.set_alpha(alpha)
    surface.blit(fond, (fx, fy))
    msg.set_alpha(alpha)
    sous.set_alpha(alpha)
    surface.blit(msg,  (LARGEUR // 2 - msg.get_width()  // 2, fy + 14))
    surface.blit(sous, (LARGEUR // 2 - sous.get_width() // 2, fy + msg.get_height() + 28))


# ── Écran de victoire finale ─────────────────────────────────────────────────

def dessiner_victoire(surface, police, frames_total):
    """Écran de fin après le niveau 5."""
    surface.fill((12, 15, 30))

    pt = pygame.font.SysFont("monospace", 40, bold=True)
    pm = pygame.font.SysFont("monospace", 20, bold=True)
    ps = pygame.font.SysFont("monospace", 14)

    titre = pt.render("FELICITATIONS !", True, JAUNE)
    surface.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 45))

    sous = pm.render("Tu as maitrise les 5 principes de l'UX Design !", True, BLANC)
    surface.blit(sous, (LARGEUR // 2 - sous.get_width() // 2, 98))

    pygame.draw.line(surface, GRIS_FONCE,
                     (LARGEUR//2 - 290, 130), (LARGEUR//2 + 290, 130), 1)

    principes = [
        ("1.  Contraste",   CYAN),
        ("2.  Affordance",  ROSE),
        ("3.  Loi de Fitts", AMBRE),
        ("4.  Consistance", VERT_VIF),
        ("5.  Feedback",    JAUNE),
    ]
    y = 148
    for texte, couleur in principes:
        ligne = pm.render(texte, True, couleur)
        surface.blit(ligne, (LARGEUR // 2 - ligne.get_width() // 2, y))
        y += 42

    pygame.draw.line(surface, GRIS_FONCE,
                     (LARGEUR//2 - 290, y+8), (LARGEUR//2 + 290, y+8), 1)

    merci = ps.render("Merci d'avoir joue a  PURRFECT UX !", True, GRIS_CLAIR)
    surface.blit(merci, (LARGEUR // 2 - merci.get_width() // 2, y + 22))

    pulse  = math.sin(pygame.time.get_ticks() * 0.003) * 0.3 + 0.7
    c_btn  = (int(VERT_VIF[0]*pulse), int(VERT_VIF[1]*pulse), int(VERT_VIF[2]*pulse))
    retour = pm.render("[ ENTREE ]  Retour au menu", True, c_btn)
    surface.blit(retour, (LARGEUR // 2 - retour.get_width() // 2, y + 75))
