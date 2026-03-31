import pygame
import random
import math
from config import JAUNE, BLANC, CYAN


def creer_particules(x, y, nombre=14):
    """Génère une liste de particules centrées en (x, y)."""
    couleurs = [JAUNE, BLANC, CYAN, (240, 140, 30), (255, 80, 30)]
    particules = []
    for _ in range(nombre):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2.5, 7.0)
        life  = random.randint(28, 50)
        particules.append({
            "x": float(x), "y": float(y),
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed - 1.5,
            "life": life, "max_life": life,
            "couleur": random.choice(couleurs),
        })
    return particules


def update_particules(particules):
    """Met à jour la liste de particules (in-place)."""
    for p in particules:
        p["x"]  += p["vx"]
        p["y"]  += p["vy"]
        p["vy"] += 0.18
        p["life"] -= 1
    particules[:] = [p for p in particules if p["life"] > 0]


def dessiner_particules(surface, particules):
    """Dessine toutes les particules."""
    for p in particules:
        ratio = p["life"] / p["max_life"]
        rayon = max(1, int(ratio * 4))
        r, g, b = p["couleur"]
        c = (int(r * ratio), int(g * ratio), int(b * ratio))
        pygame.draw.circle(surface, c, (int(p["x"]), int(p["y"])), rayon)
