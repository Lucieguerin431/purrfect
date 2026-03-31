"""
Carte mémoire : overlay animé qui présente un principe UX après chaque niveau.
"""
import pygame
from config import (BLANC, NOIR, JAUNE, CYAN, ROSE, AMBRE, VERT_VIF, LARGEUR, HAUTEUR)


class MemoryCard:
    """
    Affichage d'une carte mémo en overlay.
    Phases : entree → visible → sortie → termine
    """

    LARG_CARTE  = 650
    HAUT_CARTE  = 450
    DUREE_ENTREE = 350   # ms
    DUREE_SORTIE = 220   # ms

    def __init__(self, titre, texte_lignes, exemple_lignes, couleur_titre=JAUNE):
        self.titre          = titre
        self.texte_lignes   = texte_lignes
        self.exemple_lignes = exemple_lignes
        self.couleur_titre  = couleur_titre

        self.phase         = "entree"
        self.timer         = 0
        self.overlay_alpha = 0
        self.pulse_t       = 0.0

        cy = HAUTEUR // 2 - self.HAUT_CARTE // 2
        self.carte_y_cible = cy
        self.carte_y       = cy - 80
        self.carte_x       = LARGEUR // 2 - self.LARG_CARTE // 2

    @staticmethod
    def _ease_out(t):
        return 1.0 - (1.0 - t) ** 3

    def update(self, dt_ms):
        self.timer   += dt_ms
        self.pulse_t += dt_ms * 0.003

        if self.phase == "entree":
            t = min(1.0, self.timer / self.DUREE_ENTREE)
            e = self._ease_out(t)
            self.overlay_alpha = int(180 * e)
            self.carte_y       = self.carte_y_cible - int(80 * (1.0 - e))
            if t >= 1.0:
                self.phase  = "visible"
                self.timer  = 0
                self.carte_y = self.carte_y_cible

        elif self.phase == "sortie":
            t = min(1.0, self.timer / self.DUREE_SORTIE)
            e = self._ease_out(t)
            self.overlay_alpha = int(180 * (1.0 - e))
            self.carte_y       = self.carte_y_cible + int(80 * e)
            if t >= 1.0:
                self.phase = "termine"

    def gerer_input(self, event):
        if self.phase == "visible":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.phase = "sortie"
                self.timer = 0

    def est_termine(self):
        return self.phase == "termine"

    def dessiner(self, surface):
        import math
        # Overlay sombre
        ov = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        ov.fill((0, 0, 0, self.overlay_alpha))
        surface.blit(ov, (0, 0))

        cx = self.carte_x
        cy = self.carte_y
        cw = self.LARG_CARTE
        ch = self.HAUT_CARTE

        # Ombre portée
        pygame.draw.rect(surface, (10, 10, 20), (cx + 6, cy + 8, cw, ch))

        # Corps de la carte
        pygame.draw.rect(surface, (240, 243, 250), (cx, cy, cw, ch))
        pygame.draw.rect(surface, (28, 32, 50),    (cx, cy, cw, ch), 3)
        cr = max(0, self.couleur_titre[0] - 40)
        cg = max(0, self.couleur_titre[1] - 40)
        cb = max(0, self.couleur_titre[2] - 40)
        pygame.draw.rect(surface, (cr, cg, cb), (cx + 3, cy + 3, cw - 6, ch - 6), 1)

        # Barre de titre
        barre_h = 50
        pygame.draw.rect(surface, (22, 26, 42), (cx, cy, cw, barre_h))
        pygame.draw.rect(surface, self.couleur_titre, (cx, cy + barre_h - 3, cw, 3))

        pf_titre = pygame.font.SysFont("monospace", 22, bold=True)
        titre_s  = pf_titre.render(self.titre, True, self.couleur_titre)
        surface.blit(titre_s, (cx + cw // 2 - titre_s.get_width() // 2, cy + 12))

        # Séparateur tirets
        pf_corps = pygame.font.SysFont("monospace", 15)
        sep = pf_corps.render("─" * 60, True, (180, 185, 200))
        y   = cy + barre_h + 14
        surface.blit(sep, (cx + 20, y))
        y  += 20

        # Corps de texte
        haut_ligne = int(pf_corps.size("X")[1] * 1.65)
        for ligne in self.texte_lignes:
            if ligne:
                s = pf_corps.render(ligne, True, (50, 56, 72))
                surface.blit(s, (cx + 24, y))
            y += haut_ligne

        y += 8

        # Boîte exemple
        if self.exemple_lignes:
            pf_ex  = pygame.font.SysFont("monospace", 13)
            box_h  = len(self.exemple_lignes) * int(pf_ex.size("X")[1] * 1.5) + 16
            box_x  = cx + 20
            box_w  = cw - 40
            pygame.draw.rect(surface, (220, 235, 248), (box_x, y, box_w, box_h))
            pygame.draw.rect(surface, self.couleur_titre, (box_x, y, 4, box_h))
            ey = y + 8
            for ligne in self.exemple_lignes:
                s = pf_ex.render(ligne, True, (40, 50, 80))
                surface.blit(s, (box_x + 12, ey))
                ey += int(pf_ex.size("X")[1] * 1.5)
            y += box_h + 10

        # Bouton "Continuer"
        pf_btn  = pygame.font.SysFont("monospace", 13, bold=True)
        pulse   = math.sin(self.pulse_t) * 0.25 + 0.75
        cp      = tuple(int(c * pulse) for c in self.couleur_titre)
        btn_txt = pf_btn.render("[ ENTREE / ESPACE ]  Continuer", True, cp)
        btn_w   = btn_txt.get_width() + 40
        btn_h   = btn_txt.get_height() + 14
        btn_x   = cx + cw // 2 - btn_w // 2
        btn_y   = cy + ch - btn_h - 16
        pygame.draw.rect(surface, (22, 26, 42), (btn_x, btn_y, btn_w, btn_h), border_radius=4)
        pygame.draw.rect(surface, self.couleur_titre, (btn_x, btn_y, btn_w, btn_h), 2, border_radius=4)
        surface.blit(btn_txt, (btn_x + 20, btn_y + 7))


# ── Créateurs de cartes ──────────────────────────────────────────────────────

def creer_carte_contraste():
    return MemoryCard(
        titre="CONTRASTE",
        couleur_titre=CYAN,
        texte_lignes=[
            "Le contraste mesure la difference de luminosite",
            "entre un element et son arriere-plan.",
            "",
            "Un contraste insuffisant rend le texte illisible,",
            "en particulier pour les personnes malvoyantes.",
        ],
        exemple_lignes=[
            "WCAG 2.1 recommande un ratio minimum de 4.5:1 pour le texte",
            "et 3:1 pour les grands titres et elements graphiques.",
        ],
    )


def creer_carte_affordance():
    return MemoryCard(
        titre="LOI DE L'AFFORDANCE",
        couleur_titre=ROSE,
        texte_lignes=[
            "L'affordance designe la capacite d'un objet",
            "a suggerer visuellement son utilisation.",
            "",
            "Un bouton qui ressemble a un bouton invite au clic.",
            "Un design criard ne signifie pas fonctionnel !",
        ],
        exemple_lignes=[
            "Mauvais : faux bouton 3D flashy qui ne fait rien.",
            "Bon     : bouton plat et sobre qui ouvre vraiment le passage.",
        ],
    )


def creer_carte_fitts():
    return MemoryCard(
        titre="LOI DE FITTS",
        couleur_titre=AMBRE,
        texte_lignes=[
            "La Loi de Fitts predit le temps necessaire",
            "pour atteindre une cible selon sa taille et sa distance.",
            "",
            "Plus une cible est petite ou eloignee,",
            "plus elle est difficile a viser.",
        ],
        exemple_lignes=[
            "Taille minimale recommandee : 44x44px (mobile), 24x24px (bureau).",
            "Les boutons importants doivent etre grands et accessibles.",
        ],
    )


def creer_carte_consistance():
    return MemoryCard(
        titre="PRINCIPE DE CONSISTANCE",
        couleur_titre=VERT_VIF,
        texte_lignes=[
            "La consistance signifie utiliser les memes codes",
            "visuels et les memes interactions pour les memes actions.",
            "",
            "Une interface consistante reduit la charge cognitive",
            "et accelere l'apprentissage de l'utilisateur.",
        ],
        exemple_lignes=[
            "Mauvais : chaque porte s'ouvre d'une facon differente.",
            "Bon     : toutes les portes ont le meme bouton bleu [E].",
        ],
    )


def creer_carte_feedback():
    return MemoryCard(
        titre="PRINCIPE DE FEEDBACK",
        couleur_titre=JAUNE,
        texte_lignes=[
            "Le feedback informe l'utilisateur que son action",
            "a bien ete prise en compte par le systeme.",
            "",
            "Sans feedback, l'utilisateur doute, recommence,",
            "ou abandonne — meme si l'action a reussi.",
        ],
        exemple_lignes=[
            "Mauvais : levier sans reaction — on ne sait pas si ca marche.",
            "Bon     : barre de progression + animation = certitude.",
        ],
    )
