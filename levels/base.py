"""
Classe de base pour tous les niveaux (et le menu, et l'écran victoire).
"""
import pygame


class Level:
    """
    Chaque niveau hérite de Level et redéfinit _update et _draw_*.
    La classe gère les trucs communs : ESC pour revenir au menu,
    la popup de règle au début, la carte mémoire à la fin, etc.
    """

    NUMERO          = 0       # 0 = pas un vrai niveau (menu, victoire)
    NEXT_AFTER_CARD = "menu"  # où aller après avoir fermé la carte mémo

    def __init__(self, game):
        self.game        = game
        self.next_state  = None   # Game lit ça pour déclencher la transition
        self.carte_active = None
        self.gagne        = False
        self.popup_timer  = 0
        self.regle_ok     = False

    # ── méthodes publiques appelées par Game ────────────────────────────────

    def update(self, dt_ms, events):
        """Appelé à chaque frame par la boucle principale."""
        # ESC → retour au menu (sauf depuis le menu lui-même)
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.NUMERO > 0:
                    self.next_state = "menu"
                    return

        # si une carte mémo est ouverte, le jeu est gelé
        if self.carte_active:
            for event in events:
                self.carte_active.gerer_input(event)
            self.carte_active.update(dt_ms)
            if self.carte_active.est_termine():
                self.next_state  = self.NEXT_AFTER_CARD
                self.carte_active = None
            return

        # popup de règle au début : on attend ESPACE ou ENTRÉE
        if not self.regle_ok:
            for event in events:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.regle_ok = True
            return

        # attendre un peu après la victoire avant d'afficher la carte
        if self.gagne and self.popup_timer > 0:
            self.popup_timer += 1
            if self.popup_timer >= 210:
                self.popup_timer  = 0
                self.carte_active = self._creer_carte()
            return

        # update normal du niveau
        self._update(dt_ms, events)

    def draw(self, screen):
        """Appelé à chaque frame par la boucle principale."""
        self._draw_background(screen)
        self._draw_entities(screen)

        # la carte mémo passe par-dessus tout le reste
        if self.carte_active:
            self.carte_active.dessiner(screen)
            return

        self._draw_hud(screen)

        if self.gagne and self.popup_timer > 0:
            self._draw_popup_victoire(screen)

        if not self.regle_ok:
            self._draw_regle(screen)

    # ── méthodes à redéfinir dans chaque niveau ─────────────────────────────

    def _update(self, dt_ms, events):
        raise NotImplementedError

    def _draw_background(self, screen):
        raise NotImplementedError

    def _draw_entities(self, screen):
        raise NotImplementedError

    def _draw_hud(self, screen):
        pass

    def _draw_regle(self, screen):
        pass

    def _draw_popup_victoire(self, screen):
        pass

    def _creer_carte(self):
        """Renvoie la MemoryCard à afficher après la victoire."""
        return None

    def _marquer_victoire(self):
        """À appeler quand le joueur touche le portail."""
        if not self.gagne:
            self.gagne       = True
            self.popup_timer = 1
            if self.NUMERO > 0:
                self.game.niveaux_termines.add(self.NUMERO)
                self.game.audio.jouer_victoire()
