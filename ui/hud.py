"""
HUD unifié — remplace les 5 fonctions afficher_hud_nX.
Paramétré à la construction par niveau.
"""
import pygame
from config import (NOIR, BLANC, JAUNE, GRIS_FONCE, VERT_PORTAIL,
                    LARGEUR, HAUTEUR)

# Police partagée pour les labels de touches
_pf_key = None


def _get_pf_key():
    global _pf_key
    if _pf_key is None:
        _pf_key = pygame.font.SysFont("monospace", 11, bold=True)
    return _pf_key


def _dessiner_touche(surface, sx, sy, lbl, larg=24, haut=22, rotation=0):
    """Icône de touche clavier pixel art."""
    pf = _get_pf_key()
    pygame.draw.rect(surface, (50, 55, 65),    (sx,     sy,     larg,     haut))
    pygame.draw.rect(surface, (105, 114, 132), (sx,     sy,     larg,     haut), 1)
    pygame.draw.line(surface, (28, 32, 42),
                     (sx,     sy + haut - 1), (sx + larg - 1, sy + haut - 1), 2)
    pygame.draw.line(surface, (80, 88, 102),
                     (sx + 1, sy + 1),        (sx + larg - 2, sy + 1), 1)
    t = pf.render(lbl, True, (210, 218, 232))
    if rotation:
        t = pygame.transform.rotate(t, rotation)
    surface.blit(t, (sx + larg // 2 - t.get_width() // 2,
                     sy + haut // 2 - t.get_height() // 2))


class HUD:
    """
    HUD commun à tous les niveaux.
    Paramètres :
     - titre          : texte affiché en haut au centre
     - couleur_titre  : couleur RGB
     - has_interact   : True si la touche [E] doit apparaître
     - hint_interact  : texte du hint contextuel (ex. "[E] Interagir")
     - couleur_hint   : couleur du hint
    Les collectibles (orbes/cibles) sont passés à draw() dynamiquement.
    """

    def __init__(self, titre, couleur_titre, has_interact=False,
                 hint_interact="[ E ]  Interagir", couleur_hint=JAUNE):
        self.titre         = titre
        self.couleur_titre = couleur_titre
        self.has_interact  = has_interact
        self.hint_interact = hint_interact
        self.couleur_hint  = couleur_hint

    def draw(self, surface, clock, police, *,
             collectibles=None, nb_collectes=0,
             proche_interactible=False, gagne=False,
             msg_texte=None, msg_couleur=BLANC, msg_frames=0):
        """
        surface          : écran
        clock            : pygame.Clock (pour FPS)
        police           : police de base du jeu
        collectibles     : liste d'objets avec .collecte (orbes / cibles), ou None
        nb_collectes     : entier si les collectibles n'ont pas d'attribut .collecte
        proche_interactible : bool — affiche le hint [E]
        gagne            : bool — affiche "SORTIE TROUVEE !"
        msg_texte        : message de feedback temporaire (niveau 2)
        msg_frames       : frames restantes d'affichage du message
        """

        # FPS
        surface.blit(police.render(f"FPS : {int(clock.get_fps())}", True, NOIR), (10, 10))

        # Titre centré
        pt = pygame.font.SysFont("monospace", 17, bold=True)
        t_surf = pt.render(self.titre, True, self.couleur_titre)
        surface.blit(t_surf, (LARGEUR // 2 - t_surf.get_width() // 2, 10))

        # Progression collectibles
        if collectibles is not None:
            nb_total = len(collectibles)
            orbe_r   = 11
            esp      = 30
            total_w  = nb_total * esp - (esp - orbe_r * 2)
            ox_start = LARGEUR - total_w - 16
            oy = 20
            for i, obj in enumerate(collectibles):
                done = getattr(obj, "collecte", i < nb_collectes)
                ox = ox_start + i * esp
                pygame.draw.circle(surface, JAUNE if done else GRIS_FONCE, (ox, oy), orbe_r)
                pygame.draw.circle(surface, BLANC, (ox, oy), orbe_r, 2)
                if done:
                    pygame.draw.circle(surface, (255, 255, 200), (ox - 3, oy - 3), 3)

        # Hint contextuel [E]
        if proche_interactible and self.has_interact:
            hint = police.render(self.hint_interact, True, self.couleur_hint)
            hx   = LARGEUR // 2 - hint.get_width() // 2
            hy   = HAUTEUR - 65
            fond = pygame.Surface((hint.get_width() + 18, hint.get_height() + 10),
                                  pygame.SRCALPHA)
            fond.fill((0, 0, 0, 180))
            surface.blit(fond, (hx - 9, hy - 5))
            surface.blit(hint, (hx, hy))

        # Message feedback (niveau 2)
        if msg_texte and msg_frames > 0:
            pf_msg = pygame.font.SysFont("monospace", 14, bold=True)
            m = pf_msg.render(msg_texte, True, msg_couleur)
            surface.blit(m, (LARGEUR // 2 - m.get_width() // 2, HAUTEUR // 2 - 80))

        # Victoire
        if gagne:
            pb = pygame.font.SysFont("monospace", 36, bold=True)
            v  = pb.render("SORTIE TROUVEE !", True, VERT_PORTAIL)
            surface.blit(v, (LARGEUR // 2 - v.get_width() // 2, HAUTEUR // 2 - 50))

        # Bande du bas
        self._draw_bottom_band(surface)

    def _draw_bottom_band(self, surface):
        hud_h = 32
        hud_y = HAUTEUR - hud_h
        bg    = pygame.Surface((LARGEUR, hud_h), pygame.SRCALPHA)
        bg.fill((15, 18, 28, 200))
        surface.blit(bg, (0, hud_y))

        ky = hud_y + hud_h // 2 - 11
        kx = 12
        _dessiner_touche(surface, kx,       ky, "<")
        _dessiner_touche(surface, kx + 26,  ky, ">", rotation=90)
        _dessiner_touche(surface, kx + 52,  ky, ">", rotation=-90)
        _dessiner_touche(surface, kx + 78,  ky, ">")
        pf = _get_pf_key()
        surface.blit(pf.render("bouger", True, (160, 168, 185)), (kx + 108, ky + 5))
        _dessiner_touche(surface, kx + 184, ky, "ESPACE", larg=62)
        surface.blit(pf.render("sauter", True, (160, 168, 185)), (kx + 252, ky + 5))
        if self.has_interact:
            _dessiner_touche(surface, kx + 330, ky, "E", larg=22)
            surface.blit(pf.render("interagir", True, (160, 168, 185)), (kx + 358, ky + 5))
