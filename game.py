"""
La classe principale du jeu — boucle de jeu et gestion des transitions entre états.
J'ai refactorisé l'ancien main.py qui avait des if/elif partout, c'est beaucoup plus propre.
"""
import sys
import pygame
from config import LARGEUR, HAUTEUR, FPS, TITRE, ASSETS, NOIR
from audio import AudioManager
from gfx   import charger_paws


class Game:
    """Contient la boucle principale et gère les transitions avec un fondu noir."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((LARGEUR, HAUTEUR))
        pygame.display.set_caption(TITRE)
        try:
            pygame.display.set_icon(pygame.image.load(ASSETS["icon"]))
        except Exception:
            pass  # pas grave si l'icône est pas là

        self.clock  = pygame.time.Clock()
        self.police = pygame.font.SysFont("monospace", 14)

        self.audio = AudioManager()
        charger_paws()

        # surface pour le fondu noir entre les états
        self.fondu_surf  = pygame.Surface((LARGEUR, HAUTEUR))
        self.fondu_surf.fill(NOIR)
        self.fondu_alpha = 0
        self.fondu_vers  = None   # état cible pendant la transition

        # données accessibles depuis tous les niveaux
        self.niveaux_termines = set()
        self.frames_total     = 0

        # on commence sur le menu
        self.current_state = None
        self._changer_etat("menu")

    # ── gestion des états ────────────────────────────────────────────────────

    def _creer_etat(self, nom):
        """Crée l'instance correspondant au nom d'état donné."""
        from levels import Level1, Level2, Level3, Level4, Level5, MenuState, VictoryState
        mapping = {
            "menu"    : MenuState,
            "niveau1" : Level1,
            "niveau2" : Level2,
            "niveau3" : Level3,
            "niveau4" : Level4,
            "niveau5" : Level5,
            "victoire": VictoryState,
        }
        cls = mapping.get(nom)
        if cls is None:
            raise ValueError(f"État inconnu : {nom!r}")
        return cls(self)

    def _changer_etat(self, nom):
        """Change l'état courant et lance/arrête la musique selon le contexte."""
        self.current_state = self._creer_etat(nom)
        if nom in ("menu", "victoire"):
            self.audio.jouer_musique_menu()
        else:
            self.audio.arreter_musique()

    # ── boucle principale ────────────────────────────────────────────────────

    def run(self):
        while True:
            dt_ms  = self.clock.tick(FPS)
            events = pygame.event.get()

            # fermeture de la fenêtre
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # si l'état veut changer, on démarre un fondu vers le nouvel état
            if self.current_state.next_state and not self.fondu_vers:
                self.fondu_vers = self.current_state.next_state
                self.current_state.next_state = None

            # fondu : on monte à 255 puis on change, ensuite on redescend
            if self.fondu_vers:
                self.fondu_alpha = min(255, self.fondu_alpha + 16)
                if self.fondu_alpha >= 255:
                    self._changer_etat(self.fondu_vers)
                    self.fondu_vers  = None
            else:
                self.fondu_alpha = max(0, self.fondu_alpha - 16)

            self.current_state.update(dt_ms, events)
            self.current_state.draw(self.screen)

            # le fondu noir passe par-dessus tout
            if self.fondu_alpha > 0:
                self.fondu_surf.set_alpha(self.fondu_alpha)
                self.screen.blit(self.fondu_surf, (0, 0))

            pygame.display.flip()
