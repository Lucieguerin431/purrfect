import pygame
from config import GRAVITE, FORCE_SAUT, VITESSE_MOVE, ASSETS, ORANGE


class Player(pygame.sprite.Sprite):
    """Le chat joueur. Reçoit un AudioManager pour les sons de saut."""

    LARG = 40
    HAUT = 40

    def __init__(self, x, y, audio):
        super().__init__()
        self.audio = audio
        try:
            img = pygame.image.load(ASSETS["cat"]).convert_alpha()
            self.image = pygame.transform.scale(img, (self.LARG, self.HAUT))
        except Exception:
            self.image = pygame.Surface((self.LARG, self.HAUT))
            self.image.fill(ORANGE)
        self.rect   = self.image.get_rect(topleft=(x, y))
        self.vel_x  = 0.0
        self.vel_y  = 0.0
        self.au_sol = False

    def gerer_inputs(self):
        touches = pygame.key.get_pressed()
        self.vel_x = 0
        if touches[pygame.K_LEFT]  or touches[pygame.K_q]:
            self.vel_x = -VITESSE_MOVE
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            self.vel_x =  VITESSE_MOVE
        if (touches[pygame.K_SPACE] or touches[pygame.K_UP] or touches[pygame.K_z]) and self.au_sol:
            self.vel_y = FORCE_SAUT
            self.au_sol = False
            self.audio.jouer_saut()

    def appliquer_gravite(self):
        self.vel_y = min(self.vel_y + GRAVITE, 20)

    def deplacer_et_collider(self, plateformes, sol):
        # Axe X
        self.rect.x += int(self.vel_x)
        for p in plateformes:
            if p.est_solide() and self.rect.colliderect(p.rect):
                if self.vel_x > 0:
                    self.rect.right = p.rect.left
                elif self.vel_x < 0:
                    self.rect.left  = p.rect.right

        # Axe Y
        self.au_sol = False
        self.rect.y += int(self.vel_y)
        for p in list(plateformes) + [sol]:
            if p.est_solide() and self.rect.colliderect(p.rect):
                if self.vel_y > 0:
                    self.rect.bottom = p.rect.top
                    self.au_sol = True
                    self.vel_y  = 0
                elif self.vel_y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel_y    = 0

        # Limites écran horizontal
        from config import LARGEUR
        self.rect.x = max(0, min(self.rect.x, LARGEUR - self.rect.width))

    def update(self, plateformes, sol):
        self.gerer_inputs()
        self.appliquer_gravite()
        self.deplacer_et_collider(plateformes, sol)
