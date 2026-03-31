"""Menu principal"""
import pygame
from config import (BLANC, NOIR, GRIS_CLAIR, GRIS_FONCE, GRIS_MID, JAUNE,
                    VERT_N1, BLEU_N2, ORANGE_N3, ROSE_N4, JAUNE_N5,
                    FOND_GLOBAL, LARGEUR, HAUTEUR)
from levels.base import Level


_NIVEAUX = [
    (1, "1", VERT_N1,   "CONTRASTE",   "Rends le monde lisible"),
    (2, "2", BLEU_N2,   "AFFORDANCE",  "Trouve le vrai bouton"),
    (3, "3", ORANGE_N3, "LOI DE FITTS","Touche toutes les cibles"),
    (4, "4", ROSE_N4,   "CONSISTANCE", "Maitrise les deux zones"),
    (5, "5", JAUNE_N5,  "FEEDBACK",    "Ressens la difference"),
]


class MenuState(Level):
    NUMERO = 0   # pas de ESC depuis le menu

    def __init__(self, game):
        super().__init__(game)
        self.regle_ok = True   # pas de popup de règle dans le menu
        # Chargement et mise à l'échelle du chat pixel art
        try:
            from config import ASSETS
            img = pygame.image.load(ASSETS["cat"]).convert_alpha()
            self.chat_img = pygame.transform.scale(img, (64, 64))
        except Exception:
            self.chat_img = None

    def update(self, dt_ms, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                mapping = {
                    pygame.K_1: "niveau1",
                    pygame.K_2: "niveau2",
                    pygame.K_3: "niveau3",
                    pygame.K_4: "niveau4",
                    pygame.K_5: "niveau5",
                }
                if event.key in mapping:
                    self.next_state = mapping[event.key]

    def draw(self, screen):
        screen.fill(FOND_GLOBAL)

        pt = pygame.font.SysFont("monospace", 48, bold=True)
        ps = pygame.font.SysFont("monospace", 14)

        # Titre + chat pixel art centrés ensemble
        titre = pt.render("PURRFECT UX", True, JAUNE)
        gap_img = 18   # espace entre l'image et le texte
        img_w   = self.chat_img.get_width() if self.chat_img else 0
        groupe_w = img_w + (gap_img if self.chat_img else 0) + titre.get_width()
        gx = LARGEUR // 2 - groupe_w // 2
        gy = 26
        if self.chat_img:
            screen.blit(self.chat_img, (gx, gy))
        screen.blit(titre, (gx + img_w + (gap_img if self.chat_img else 0),
                             gy + 64 // 2 - titre.get_height() // 2))

        sous = ps.render("Jeu de plateforme educatif sur l'UX Design", True, GRIS_CLAIR)
        screen.blit(sous, (LARGEUR // 2 - sous.get_width() // 2, 92))

        pygame.draw.line(screen, GRIS_FONCE, (LARGEUR//2 - 300, 118), (LARGEUR//2 + 300, 118), 1)

        # Entrées de niveaux
        boite_w = 480
        boite_h = 64
        gap     = 12
        y_start = 136
        termines = self.game.niveaux_termines

        pm = pygame.font.SysFont("monospace", 15, bold=True)
        pb = pygame.font.SysFont("monospace", 11, bold=True)

        for idx, (num, touche, couleur, nom, sous_titre) in enumerate(_NIVEAUX):
            fait    = num in termines
            bx      = LARGEUR // 2 - boite_w // 2
            by      = y_start + idx * (boite_h + gap)
            fond_c  = (30, 50, 35) if fait else (30, 34, 50)

            pygame.draw.rect(screen, fond_c, (bx, by, boite_w, boite_h), border_radius=6)
            bord_c = couleur if fait else (50, 60, 80)
            pygame.draw.rect(screen, bord_c, (bx, by, boite_w, boite_h), 2, border_radius=6)

            # Touche
            pygame.draw.rect(screen, (50, 55, 65), (bx+12, by+14, 30, 26), border_radius=4)
            pygame.draw.rect(screen, (100, 110, 130), (bx+12, by+14, 30, 26), 1, border_radius=4)
            kt = pb.render(touche, True, BLANC)
            screen.blit(kt, (bx + 27 - kt.get_width()//2, by + 27 - kt.get_height()//2))

            # Nom + sous-titre
            nt = pm.render(nom, True, couleur)
            screen.blit(nt, (bx + 56, by + 10))
            st = ps.render(sous_titre, True, GRIS_MID)
            screen.blit(st, (bx + 56, by + 33))

            # Badge
            badge_c = (80, 220, 100) if fait else GRIS_MID
            badge_t = pb.render("OK" if fait else "?", True, badge_c)
            screen.blit(badge_t, (bx + boite_w - badge_t.get_width() - 16, by + 22))

        # Instructions bas
        aide = ps.render("Appuie sur  1, 2, 3, 4  ou  5  pour choisir un niveau", True, GRIS_MID)
        esc  = ps.render("ESC dans un niveau : retour au menu", True, GRIS_FONCE)
        screen.blit(aide, (LARGEUR // 2 - aide.get_width() // 2, HAUTEUR - 52))
        screen.blit(esc,  (LARGEUR // 2 - esc.get_width()  // 2, HAUTEUR - 30))
