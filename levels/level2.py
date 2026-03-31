"""Niveau 2 — Affordance (Les Boutons)"""
import pygame
from config import BLEU_N2, FOND_N2, ROSE, ROUGE, VERT_VIF, LARGEUR, HAUTEUR
from entities import (Player, Platform, ConditionalPlatform, ExitPortal,
                      Button, creer_particules, update_particules, dessiner_particules)
from ui import HUD, creer_carte_affordance
from ui.popups import dessiner_regle, dessiner_popup_victoire
from gfx import dessiner_paw
from levels.base import Level


class Level2(Level):
    NUMERO          = 2
    NEXT_AFTER_CARD = "menu"

    def __init__(self, game):
        super().__init__(game)
        audio = game.audio

        self.sol = Platform(0, 525, LARGEUR, 18, couleur=(45, 48, 58))

        self.normales = [
            Platform( 20, 510, 190, 18, BLEU_N2),
            Platform(260, 468, 180, 18, BLEU_N2),
            Platform(475, 428, 180, 18, BLEU_N2),
            Platform( 78, 352, 148, 18, BLEU_N2),
            Platform(590, 332, 148, 18, BLEU_N2),
            Platform(638, 168, 130, 18, BLEU_N2),
        ]

        self.faux_a = Button(350, 452, est_vrai=False, label="APPUIE !")
        self.faux_b = Button(565, 412, est_vrai=False, label="CLIQUE !", design="lien")
        self.vrai_c = Button(152, 337, est_vrai=True,  label="Ouvrir")
        self.boutons = [self.faux_a, self.faux_b, self.vrai_c]

        self.cond_platforms = [
            ConditionalPlatform(320, 288, 150, 18, self.vrai_c, BLEU_N2),
            ConditionalPlatform(510, 228, 150, 18, self.vrai_c, BLEU_N2),
        ]

        self.portail = ExitPortal(652, 82)
        self.joueur  = Player(50, 460, audio)

        self.erreur_surf  = pygame.Surface((LARGEUR, HAUTEUR))
        self.erreur_surf.fill(ROUGE)
        self.erreur_flash = 0
        self.msg_texte    = ""
        self.msg_couleur  = (200, 200, 200)
        self.msg_frames   = 0
        self.particules   = []

        self.hud = HUD("NIVEAU 2 : AFFORDANCE", BLEU_N2, has_interact=True,
                       hint_interact="[ E ]  Interagir")

        self._regle_cfg = {
            "titre"      : "NIVEAU 2 — Affordance",
            "couleur"    : ROSE,
            "has_interact": True,
            "lignes"     : [
                "Certains elements semblent interactifs mais ne font rien.",
                "D'autres, plus discrets, sont les vrais controles.",
                "",
                "Approche-toi d'un element et appuie sur [ E ] pour interagir.",
                "Trouve celui qui ouvre le passage vers la sortie !",
            ],
        }

    def _update(self, dt_ms, events):
        toutes = self.normales + self.cond_platforms

        # Input [E]
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                for b in self.boutons:
                    if b.est_proche(self.joueur):
                        ok = b.appuyer()
                        if ok:
                            self.msg_texte   = "Oui ! Ce bouton a l'air d'un bouton."
                            self.msg_couleur = VERT_VIF
                            self.msg_frames  = 200
                        else:
                            self.msg_texte   = "Hmm... Ce bouton-la ?"
                            self.msg_couleur = ROUGE
                            self.msg_frames  = 120
                            self.erreur_flash = 24
                        break

        vrais_ok  = all(b.active for b in self.boutons if b.est_vrai)
        c_portail = 100 if vrais_ok else 50

        for b in self.boutons:
            b.update(dt_ms)
        for p in self.cond_platforms:
            p.update()

        self.joueur.update(toutes, self.sol)
        self.portail.update(dt_ms)

        if vrais_ok and self.portail.tester_collision(self.joueur, c_portail):
            self._marquer_victoire()

        if self.erreur_flash > 0: self.erreur_flash -= 1
        if self.msg_frames  > 0: self.msg_frames    -= 1
        update_particules(self.particules)

    def _draw_background(self, screen):
        screen.fill(FOND_N2)
        dessiner_paw(screen, "n2")

    def _draw_entities(self, screen):
        vrais_ok  = all(b.active for b in self.boutons if b.est_vrai)
        c_portail = 100 if vrais_ok else 50

        screen.blit(self.sol.image, self.sol.rect)
        for p in self.normales:
            screen.blit(p.image, p.rect)
        for p in self.cond_platforms:
            p.draw(screen)
        for b in self.boutons:
            b.dessiner(screen)
        self.portail.dessiner(screen, c_portail)

        if self.erreur_flash > 0:
            self.erreur_surf.set_alpha(min(90, self.erreur_flash * 4))
            screen.blit(self.erreur_surf, (0, 0))

        screen.blit(self.joueur.image, self.joueur.rect)

    def _draw_hud(self, screen):
        proche = any(b.est_proche(self.joueur) for b in self.boutons)
        self.hud.draw(screen, self.game.clock, self.game.police,
                      proche_interactible=proche,
                      gagne=self.gagne,
                      msg_texte=self.msg_texte,
                      msg_couleur=self.msg_couleur,
                      msg_frames=self.msg_frames)

    def _draw_regle(self, screen):
        dessiner_regle(screen, self.game.police, self._regle_cfg)

    def _draw_popup_victoire(self, screen):
        dessiner_popup_victoire(screen, self.game.police, self.popup_timer,
                                "Tu as trouve le bon bouton  :)")

    def _creer_carte(self):
        return creer_carte_affordance()
