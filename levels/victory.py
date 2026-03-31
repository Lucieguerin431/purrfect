"""Écran de victoire finale"""
import pygame
from levels.base import Level
from ui.popups import dessiner_victoire


class VictoryState(Level):
    NUMERO = 0   # pas de numéro de niveau

    def __init__(self, game):
        super().__init__(game)
        self.regle_ok = True

    def update(self, dt_ms, events):
        self.game.frames_total += 1
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.next_state = "menu"

    def draw(self, screen):
        dessiner_victoire(screen, self.game.police, self.game.frames_total)
