"""Niveau 5 — Feedback"""
import pygame
from config import (JAUNE_N5, JAUNE, FOND_N5_SILENT, FOND_N5_REACT,
                    LARGEUR, HAUTEUR)
from entities import (Player, Platform, FeedbackPlatform, ExitPortal,
                      FeedbackLever, HiddenText,
                      update_particules, dessiner_particules)
from ui import HUD, creer_carte_feedback
from ui.popups import dessiner_regle, dessiner_popup_victoire
from gfx import dessiner_paw
from levels.base import Level


class Level5(Level):
    NUMERO          = 5
    NEXT_AFTER_CARD = "victoire"   # va à l'écran de victoire finale

    def __init__(self, game):
        super().__init__(game)
        audio = game.audio
        c_sil = (65, 65, 70)
        c_rsp = (50, 80, 50)

        self.sol = Platform(0, 525, LARGEUR, 18, couleur=(18, 18, 22))

        self.leviers = [
            FeedbackLever( 45, 465, "silent",     delai=150),
            FeedbackLever(205, 465, "silent",     delai=130),
            FeedbackLever(455, 465, "responsive", delai= 90),
            FeedbackLever(610, 465, "responsive", delai= 80),
            FeedbackLever(752, 455, "responsive", delai= 55),
        ]

        self.fp_list = [
            FeedbackPlatform( 90, 510,  70, 16, "silent",     self.leviers[0]),
            FeedbackPlatform(250, 510,  80, 16, "silent",     self.leviers[1]),
            FeedbackPlatform(490, 510,  70, 16, "responsive", self.leviers[2]),
            FeedbackPlatform(645, 510,  65, 16, "responsive", self.leviers[3]),
        ]

        self.normales = [
            Platform(  0, 510,  90, 16, couleur=c_sil),
            Platform(160, 510,  90, 16, couleur=c_sil),
            Platform(330, 510,  60, 16, couleur=c_sil),
            Platform(410, 510,  80, 16, couleur=c_rsp),
            Platform(560, 510,  80, 16, couleur=c_rsp),
            Platform(710, 510,  90, 16, couleur=c_rsp),
        ]

        self.textes = [
            HiddenText(185, 30, "ZONE SANS FEEDBACK",  seuil=0, couleur=(140, 140, 140)),
            HiddenText(600, 30, "ZONE AVEC FEEDBACK",  seuil=0, couleur=( 80, 220, 110)),
        ]

        self.portail = ExitPortal(752, 420)
        self.joueur  = Player(30, 460, audio)

        self.hud = HUD("NIVEAU 5 : FEEDBACK", JAUNE_N5, has_interact=True,
                       hint_interact="[ E ]  Activer le levier",
                       couleur_hint=JAUNE)

        self._regle_cfg = {
            "titre"      : "NIVEAU 5 — Feedback",
            "couleur"    : JAUNE,
            "has_interact": True,
            "lignes"     : [
                "Le feedback informe l'utilisateur que son action a ete prise en compte.",
                "Sans feedback, on ne sait pas si ca marche !",
                "",
                "Active les leviers [E] et observe la difference",
                "entre la zone muette (gauche) et la zone reactive (droite).",
            ],
        }

    def _update(self, dt_ms, events):
        toutes = self.normales + self.fp_list

        # Input [E]
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                for lv in self.leviers:
                    if lv.est_proche(self.joueur) and lv.etat == "off":
                        lv.appuyer()
                        break

        self.joueur.update(toutes, self.sol)
        for lv in self.leviers:
            lv.update(dt_ms)
        for fp in self.fp_list:
            fp.update()
        self.portail.update(dt_ms)

        toutes_ok = all(lv.active for lv in self.leviers)
        c_portail = 100 if toutes_ok else 40
        if toutes_ok and self.portail.tester_collision(self.joueur, c_portail):
            self._marquer_victoire()
            self.game.frames_total = 0   # remet le compteur pour l'écran victoire

    def _draw_background(self, screen):
        pygame.draw.rect(screen, FOND_N5_SILENT, (0,   0, 400, HAUTEUR))
        pygame.draw.rect(screen, FOND_N5_REACT,  (400, 0, 400, HAUTEUR))
        pygame.draw.rect(screen, (25, 25, 25),   (395, 0,  10, HAUTEUR))
        dessiner_paw(screen, "n5")

    def _draw_entities(self, screen):
        toutes_ok = all(lv.active for lv in self.leviers)
        c_portail = 100 if toutes_ok else 40

        screen.blit(self.sol.image, self.sol.rect)
        for p in self.normales:
            screen.blit(p.image, p.rect)
        for t in self.textes:
            t.dessiner(screen, 100)
        for fp in self.fp_list:
            fp.dessiner(screen)
        for lv in self.leviers:
            lv.dessiner(screen)
        self.portail.dessiner(screen, c_portail)
        screen.blit(self.joueur.image, self.joueur.rect)

    def _draw_hud(self, screen):
        proche = any(
            lv.est_proche(self.joueur) and lv.etat == "off"
            for lv in self.leviers
        )
        self.hud.draw(screen, self.game.clock, self.game.police,
                      proche_interactible=proche, gagne=self.gagne)

    def _draw_regle(self, screen):
        dessiner_regle(screen, self.game.police, self._regle_cfg)

    def _draw_popup_victoire(self, screen):
        dessiner_popup_victoire(screen, self.game.police, self.popup_timer,
                                "Tu as ressenti la difference  :)")

    def _creer_carte(self):
        return creer_carte_feedback()
