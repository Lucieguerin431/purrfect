"""Niveau 4 — Consistance"""
import pygame
from config import (ROSE_N4, VERT_VIF, FOND_N4_CHAOS, FOND_N4_ORDRE,
                    LARGEUR, HAUTEUR)
from entities import (Player, Platform, InconsistentPlatform, ExitPortal,
                      ChaosDoor, ConsistentDoor,
                      creer_particules, update_particules, dessiner_particules)
from ui import HUD, creer_carte_consistance
from ui.popups import dessiner_regle, dessiner_popup_victoire
from gfx import dessiner_paw
from levels.base import Level


class Level4(Level):
    NUMERO          = 4
    NEXT_AFTER_CARD = "menu"

    def __init__(self, game):
        super().__init__(game)
        audio = game.audio

        self.sol = Platform(0, 525, LARGEUR, 18, couleur=(25, 18, 35))

        self.normales = [
            Platform(388, 510,  64, 16, couleur=(60, 60, 60)),
            Platform(452, 510, 348, 16, couleur=ROSE_N4),
        ]

        self.incoherentes = [
            InconsistentPlatform(  0, 510, 388, 16),
            InconsistentPlatform( 30, 430,  70, 12),
            InconsistentPlatform(150, 390,  70, 12),
            InconsistentPlatform(270, 360,  80, 12),
        ]

        self.chaos_doors = [
            ChaosDoor(118, 420, "JUMP", timeout=1800),
            ChaosDoor(265, 420, "WAIT", timeout=1800),
        ]

        self.consistent_doors = [
            ConsistentDoor(487, 420, 465, 490),
            ConsistentDoor(577, 420, 555, 490),
            ConsistentDoor(667, 420, 645, 490),
        ]

        self.portail    = ExitPortal(726, 425)
        self.joueur     = Player(40, 460, audio)
        self.particules = []

        self.hud = HUD("NIVEAU 4 : CONSISTANCE", ROSE_N4, has_interact=True,
                       hint_interact="[ E ]  Appuyer le bouton",
                       couleur_hint=(100, 180, 255))

        self._regle_cfg = {
            "titre"      : "NIVEAU 4 — Consistance",
            "couleur"    : VERT_VIF,
            "has_interact": True,
            "cw": 600, "ch": 380,
            "lignes"     : [
                "ZONE INCOHERENTE (gauche) : chaque porte s'ouvre differemment.",
                "Explore et essaie pour trouver comment !",
                "",
                "ZONE COHERENTE (droite) : toutes les portes fonctionnent",
                "de la meme facon : approche-toi du bouton bleu et appuie [E].",
            ],
        }

    def _update(self, dt_ms, events):
        toutes = (self.incoherentes + self.normales +
                  self.chaos_doors  + self.consistent_doors)

        # Input [E] — portes cohérentes
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                for porte in self.consistent_doors:
                    if porte.est_pres_bouton(self.joueur) and not porte.bouton_active:
                        porte.appuyer_bouton()
                        break

        self.joueur.update(toutes, self.sol)
        for p in self.incoherentes:
            p.update()
        for porte in self.chaos_doors:
            porte.update(self.joueur)
        for porte in self.consistent_doors:
            porte.update()
        self.portail.update(dt_ms)

        toutes_ok = all(cd.ouverte for cd in self.consistent_doors)
        c_portail = 100 if toutes_ok else 40
        if toutes_ok and self.portail.tester_collision(self.joueur, c_portail):
            self._marquer_victoire()

        update_particules(self.particules)

    def _draw_background(self, screen):
        pygame.draw.rect(screen, FOND_N4_CHAOS, (0,   0, 400, HAUTEUR))
        pygame.draw.rect(screen, FOND_N4_ORDRE, (400, 0, 400, HAUTEUR))
        pygame.draw.rect(screen, (35, 35, 35),  (388, 0,  24, HAUTEUR))
        dessiner_paw(screen, "n4")

        # Labels de zone
        pf = pygame.font.SysFont("monospace", 16, bold=True)
        tc = pf.render("ZONE INCOHERENTE", True, (200, 80, 130))
        to = pf.render("ZONE COHERENTE",   True, (80, 160, 220))
        screen.blit(tc, (200 - tc.get_width()//2, 30))
        screen.blit(to, (600 - to.get_width()//2, 30))

    def _draw_entities(self, screen):
        toutes_ok = all(cd.ouverte for cd in self.consistent_doors)
        c_portail = 100 if toutes_ok else 40

        screen.blit(self.sol.image, self.sol.rect)
        for p in self.incoherentes:
            screen.blit(p.image, p.rect)
        for p in self.normales:
            screen.blit(p.image, p.rect)
        for porte in self.chaos_doors:
            if porte.rect.y > -porte.HAUT:
                screen.blit(porte.image, porte.rect)
            porte.dessiner_hint(screen)
        for porte in self.consistent_doors:
            porte.dessiner(screen)
        self.portail.dessiner(screen, c_portail)
        screen.blit(self.joueur.image, self.joueur.rect)
        dessiner_particules(screen, self.particules)

    def _draw_hud(self, screen):
        proche = any(
            cd.est_pres_bouton(self.joueur) and not cd.bouton_active
            for cd in self.consistent_doors
        )
        self.hud.draw(screen, self.game.clock, self.game.police,
                      proche_interactible=proche, gagne=self.gagne)

    def _draw_regle(self, screen):
        dessiner_regle(screen, self.game.police, self._regle_cfg)

    def _draw_popup_victoire(self, screen):
        dessiner_popup_victoire(screen, self.game.police, self.popup_timer,
                                "Tu as maitrise la zone coherente  :)")

    def _creer_carte(self):
        return creer_carte_consistance()
