"""Niveau 1 — Contraste"""
import pygame
from config import (VERT_VIF, VERT_N1, FOND_N1, CYAN, JAUNE, ROSE, VIOLET,
                    LARGEUR, HAUTEUR, GAIN_ORBE)
from entities import (Player, Platform, ThresholdPlatform, ExitPortal,
                      ContrastOrb, creer_particules, update_particules,
                      dessiner_particules)
from ui import HUD, creer_carte_contraste
from ui.popups import dessiner_regle, dessiner_popup_victoire
from gfx import dessiner_paw
from levels.base import Level


class Level1(Level):
    NUMERO          = 1
    NEXT_AFTER_CARD = "menu"

    def __init__(self, game):
        super().__init__(game)
        audio = game.audio

        # Sol
        self.sol = Platform(0, 525, LARGEUR, 18, couleur=(45, 48, 58))

        # Plateformes normales
        self.normales = [
            Platform(20,  480, 180, 16, VERT_N1),
            Platform(260, 440, 130, 16, VERT_N1),
            Platform(460, 400, 140, 16, VERT_N1),
            Platform(100, 340, 120, 16, VERT_N1),
            Platform(630, 370, 120, 16, VERT_N1),
        ]

        # Plateformes à seuil
        self.seuil_platforms = []
        for (x, y, w, h) in [(240,330,130,16),(420,280,110,16),(580,250,120,16)]:
            self.seuil_platforms.append(ThresholdPlatform(x, y, w, h, seuil=20, couleur=CYAN))
        for (x, y, w, h) in [(80,260,120,16),(320,210,130,16),(520,180,120,16)]:
            self.seuil_platforms.append(ThresholdPlatform(x, y, w, h, seuil=40, couleur=JAUNE))
        for (x, y, w, h) in [(160,190,100,16),(380,160,120,16),(520,130,100,16),(640,160,110,16)]:
            self.seuil_platforms.append(ThresholdPlatform(x, y, w, h, seuil=60, couleur=ROSE))
        for (x, y, w, h) in [(355,130,140,16),(565,110,130,16)]:
            self.seuil_platforms.append(ThresholdPlatform(x, y, w, h, seuil=80, couleur=VIOLET))

        # Orbes
        self.orbes = [
            ContrastOrb(115, 466),
            ContrastOrb(350, 436),
            ContrastOrb(658, 300),
            ContrastOrb(380, 220),
            ContrastOrb(598,  62),
        ]

        self.portail   = ExitPortal(658, 28)
        self.joueur    = Player(60, 480, audio)

        # Overlay gris
        self.overlay    = pygame.Surface((LARGEUR, HAUTEUR))
        self.overlay.fill((160, 162, 170))
        self.flash_surf = pygame.Surface((LARGEUR, HAUTEUR))
        self.flash_surf.fill((255, 255, 200))

        self.contraste   = 0
        self.nb_collectes = 0
        self.particules  = []
        self.flash_alpha = 0

        # HUD
        self.hud = HUD("NIVEAU 1 : CONTRASTE", VERT_N1, has_interact=False)

        # Config popup règle
        self._regle_cfg = {
            "titre"  : "NIVEAU 1 — Contraste",
            "couleur": CYAN,
            "has_interact": False,
            "lignes" : [
                "Les interfaces a faible contraste sont difficiles a lire.",
                "Collecte toutes les orbes de couleur pour augmenter",
                "le contraste du niveau, puis atteins le portail de sortie.",
                "",
                "Plus tu collectes d'orbes, plus le monde devient lisible !",
            ],
        }

    def _update(self, dt_ms, events):
        toutes = self.normales + self.seuil_platforms
        for p in self.seuil_platforms:
            p.update(self.contraste)
        self.joueur.update(toutes, self.sol)

        for o in self.orbes:
            o.update(dt_ms)
            if not o.collecte and o.rect_collision().colliderect(self.joueur.rect):
                o.collecter()
                self.contraste    = min(100, self.contraste + GAIN_ORBE)
                self.nb_collectes += 1
                self.flash_alpha  = 210
                self.particules  += creer_particules(o.x_base, o.y_base)

        self.portail.update(dt_ms)
        if self.portail.tester_collision(self.joueur, self.contraste):
            self._marquer_victoire()

        self.flash_alpha = max(0, self.flash_alpha - 11)
        update_particules(self.particules)

    def _draw_background(self, screen):
        screen.fill(FOND_N1)
        dessiner_paw(screen, "n1")

    def _draw_entities(self, screen):
        screen.blit(self.sol.image, self.sol.rect)
        for p in self.normales:
            screen.blit(p.image, p.rect)
        for p in self.seuil_platforms:
            screen.blit(p.image, p.rect)
        self.portail.dessiner(screen, self.contraste)

        # Overlay gris (désaturation)
        if self.contraste < 100:
            self.overlay.set_alpha(int(185 * (1.0 - self.contraste / 100.0)))
            screen.blit(self.overlay, (0, 0))

        # Éléments après overlay (toujours colorés)
        for o in self.orbes:
            o.dessiner(screen)
        screen.blit(self.joueur.image, self.joueur.rect)
        dessiner_particules(screen, self.particules)

        if self.flash_alpha > 0:
            self.flash_surf.set_alpha(self.flash_alpha)
            screen.blit(self.flash_surf, (0, 0))

    def _draw_hud(self, screen):
        self.hud.draw(screen, self.game.clock, self.game.police,
                      collectibles=self.orbes,
                      gagne=self.gagne)

    def _draw_regle(self, screen):
        dessiner_regle(screen, self.game.police, self._regle_cfg)

    def _draw_popup_victoire(self, screen):
        dessiner_popup_victoire(screen, self.game.police, self.popup_timer,
                                "Tu as corrige le manque de contraste  :)")

    def _creer_carte(self):
        return creer_carte_contraste()
