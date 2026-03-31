import pygame
import random
from config import ASSETS


class AudioManager:
    """Gère tous les sons et la musique de fond."""

    def __init__(self):
        self.sons = {}
        self._charger()

    def _charger(self):
        try:
            self.sons["saut"] = [
                pygame.mixer.Sound(ASSETS["jump1"]),
                pygame.mixer.Sound(ASSETS["jump2"]),
            ]
            for s in self.sons["saut"]:
                s.set_volume(0.6)
        except Exception as e:
            print(f"Sons de saut non chargés : {e}")

        try:
            self.sons["victoire"] = pygame.mixer.Sound(ASSETS["victoire"])
            self.sons["victoire"].set_volume(0.8)
        except Exception as e:
            print(f"Son victoire non chargé : {e}")

    def jouer_saut(self):
        if "saut" in self.sons:
            random.choice(self.sons["saut"]).play()

    def jouer_victoire(self):
        if "victoire" in self.sons:
            self.sons["victoire"].play()

    def jouer_musique_menu(self):
        """Lance le ronron en boucle (menu et victoire)."""
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.load(ASSETS["musique"])
                pygame.mixer.music.set_volume(0.4)
                pygame.mixer.music.play(-1)
        except Exception as e:
            print(f"Musique menu non chargée : {e}")

    def arreter_musique(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
