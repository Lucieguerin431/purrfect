# ── Configuration centrale ─────────────────────────────────────────────────

# Écran & boucle
LARGEUR  = 800
HAUTEUR  = 600
FPS      = 60
TITRE    = "Purrfect UX"

# Physique
GRAVITE      = 0.6
FORCE_SAUT   = -14
VITESSE_MOVE = 5
GAIN_ORBE    = 20        # % de contraste par orbe
TUTORIEL_DUREE = 300     # frames

# ── Palette ─────────────────────────────────────────────────────────────────
BLANC        = (255, 255, 255)
NOIR         = (0,   0,   0  )
GRIS_CLAIR   = (200, 200, 200)
GRIS_FONCE   = (60,  60,  60 )
GRIS_MID     = (128, 128, 128)
ORANGE       = (230, 120, 40 )   # joueur
VERT_VIF     = (60,  200, 80 )   # plateformes normales
BLEU_CIEL    = (140, 200, 230)
BLEU_NUIT    = (55,  65,  90 )
CYAN         = (0,   200, 210)
JAUNE        = (255, 210, 30 )
ROSE         = (230, 80,  150)
VIOLET       = (160, 80,  210)
VERT_PORTAIL = (80,  255, 160)
ROUGE        = (220, 50,  50 )
AMBRE        = (200, 155, 70 )

# Couleurs identitaires par niveau
VERT_N1    = (36,  181, 0  )   # Contraste    #24B500
BLEU_N2    = (105, 182, 255)   # Affordance   #69B6FF
ORANGE_N3  = (240, 112, 0  )   # Loi de Fitts #F07000
ROSE_N4    = (255, 0,   123)   # Consistance  #FF007B
JAUNE_N5   = (255, 205, 42 )   # Feedback     #FFCD2A

# Fonds accordés aux couleurs primaires
FOND_GLOBAL    = (25,  25,  30 )   # #19191E — menu / global
FOND_N1        = (20,  45,  18 )   # vert sombre
FOND_N2        = (18,  22,  52 )   # bleu sombre
FOND_N3        = (50,  28,  16 )   # orange sombre
FOND_N4_CHAOS  = (58,  12,  38 )   # magenta sombre
FOND_N4_ORDRE  = (28,  16,  50 )   # violet sombre
FOND_N5_SILENT = (38,  34,  18 )   # jaune-gris sombre
FOND_N5_REACT  = (52,  46,  16 )   # jaune chaud sombre

# ── Chemins des assets ──────────────────────────────────────────────────────
import os as _os
_BASE = _os.path.dirname(_os.path.abspath(__file__))
def _asset(p): return _os.path.join(_BASE, p)

ASSETS = {
    "cat"     : _asset("assets/cat.png"),
    "icon"    : _asset("assets/cat.png"),
    "jump1"   : _asset("assets/cat-meow-jump.mp3"),
    "jump2"   : _asset("assets/cat-meow-jump-2.mp3"),
    "victoire": _asset("assets/funny-meow.mp3"),
    "musique" : _asset("assets/freesound_community-cat-is-purring-27823.mp3"),
    "paw_n1"  : _asset("assets/paw-green.png"),
    "paw_n2"  : _asset("assets/paw-blue.png"),
    "paw_n3"  : _asset("assets/paw-orange.png"),
    "paw_n4"  : _asset("assets/paw-pink.png"),
    "paw_n5"  : _asset("assets/paw-yellow.png"),
}
