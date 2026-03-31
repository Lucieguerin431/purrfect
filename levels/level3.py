"""Niveau 3 — Loi de Fitts"""
import pygame
from config import ORANGE_N3, AMBRE, FOND_N3, LARGEUR
from entities import (Player, Platform, ExitPortal, FittsTarget,
                      creer_particules, update_particules, dessiner_particules)
from ui import HUD, creer_carte_fitts
from ui.popups import dessiner_regle, dessiner_popup_victoire
from gfx import dessiner_paw
from levels.base import Level


class Level3(Level):
    NUMERO          = 3
    NEXT_AFTER_CARD = "menu"

    def __init__(self, game):
        super().__init__(game)
        audio = game.audio

        self.sol = Platform(0, 525, LARGEUR, 18, couleur=(120, 90, 40))

        self.normales = [
            Platform( 20, 520, 200, 18, ORANGE_N3),
            Platform(270, 460, 140, 18, ORANGE_N3),
            Platform(460, 400, 120, 18, ORANGE_N3),
            Platform(100, 360, 120, 18, ORANGE_N3),
            Platform(560, 310, 130, 18, ORANGE_N3),
            Platform(280, 260, 150, 18, ORANGE_N3),
            Platform( 50, 200, 120, 18, ORANGE_N3),
            Platform(620, 160, 130, 18, ORANGE_N3),
            Platform(698, 105,  70, 18, ORANGE_N3),
        ]

        self.cibles = [
            FittsTarget(340, 498, 30),
            FittsTarget(520, 438, 22),
            FittsTarget(160, 398, 14),
            FittsTarget(360, 298, 30),
            FittsTarget(733,  87,  6),
        ]

        self.portail    = ExitPortal(652, 76)
        self.joueur     = Player(60, 480, audio)
        self.particules = []

        self.hud = HUD("NIVEAU 3 : LOI DE FITTS", ORANGE_N3)

        self._regle_cfg = {
            "titre"  : "NIVEAU 3 — Loi de Fitts",
            "couleur": AMBRE,
            "has_interact": False,
            "lignes" : [
                "Plus une cible est petite ou loin, plus elle est difficile a atteindre.",
                "C'est la Loi de Fitts : un principe fondamental de l'UX.",
                "",
                "Touche toutes les cibles pour ouvrir le portail de sortie.",
                "Observe comment la taille change ton experience !",
            ],
        }

    def _update(self, dt_ms, events):
        self.joueur.update(self.normales, self.sol)

        for c in self.cibles:
            c.update(dt_ms)
            if not c.collecte and c.rect_collision().colliderect(self.joueur.rect):
                c.collecte = True
                self.particules += creer_particules(int(c.x_base), int(c.y_base))

        toutes_ok = all(c.collecte for c in self.cibles)
        c_portail = 100 if toutes_ok else 40

        self.portail.update(dt_ms)
        if toutes_ok and self.portail.tester_collision(self.joueur, c_portail):
            self._marquer_victoire()

        update_particules(self.particules)

    def _draw_background(self, screen):
        screen.fill(FOND_N3)
        dessiner_paw(screen, "n3")

    def _draw_entities(self, screen):
        toutes_ok = all(c.collecte for c in self.cibles)
        c_portail = 100 if toutes_ok else 40

        screen.blit(self.sol.image, self.sol.rect)
        for p in self.normales:
            screen.blit(p.image, p.rect)
        self.portail.dessiner(screen, c_portail)
        for c in self.cibles:
            c.dessiner(screen)
        screen.blit(self.joueur.image, self.joueur.rect)
        dessiner_particules(screen, self.particules)

    def _draw_hud(self, screen):
        self.hud.draw(screen, self.game.clock, self.game.police,
                      collectibles=self.cibles,
                      gagne=self.gagne)

    def _draw_regle(self, screen):
        dessiner_regle(screen, self.game.police, self._regle_cfg)

    def _draw_popup_victoire(self, screen):
        dessiner_popup_victoire(screen, self.game.police, self.popup_timer,
                                "Tu as touche toutes les cibles  :)")

    def _creer_carte(self):
        return creer_carte_fitts()
