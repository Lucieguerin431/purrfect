Purrfect UX
=============

Petit jeu plateforme pédagogique centré sur des principes d'UX (contraste, affordance, loi de Fitts, consistance, feedback).

**Requirements**:
- Python 3.8+
- pygame

Installation rapide
-------------------

Installez pygame :

```bash
pip install pygame
```

Lancer le jeu
-------------

La version moderne du lanceur est `main.py`. Pour démarrer :

```bash
python main.py
```

Contrôles
--------
- Déplacement gauche/droite : flèches ou `Q` / `D`
- Saut : `Espace`, flèche haut ou `Z`
- Interaction (bouton/levier) : `E`

Structure du projet
-------------------
- `main.py` : point d'entrée moderne (utilise `Game` dans `game.py`).
- `game.py` : boucle principale et gestion d'états.
- `config.py` : constantes et chemins vers les assets.
- `gfx.py`, `audio.py` : utilitaires graphiques et sonores.
- `levels/` : définitions des niveaux (`level1.py` … `level5.py`, `menu.py`, `victory.py`).
- `entities/` : joueurs, plateformes, portes, boutons, orbes, particules.
- `ui/` : HUD, popups, memory card.
- `assets/` : images et sons (doit rester présent à la racine du projet).

Développement & Debug
---------------------
- Si des images ou sons ne chargent pas, vérifiez les chemins dans `config.py` et l'existence des fichiers dans le dossier `assets`.
- Pour déboguer les portes/objets interactifs, ajoutez des `print()` temporaires dans `entities/` (par ex. `interactible.py`) pour afficher états et compteurs.


Notes sur l'utilisation de l'IA
---------------------
Ce jeu a été développé avec un petit coup de pouce de l'IA. Je m'en suis servi comme d'un outil pour :

- Le Clean Code : Elle m'a aidé à structurer l'architecture globale pour que tout soit bien rangé.

- La résolution de bug.

- Elle a rédigé une partie des commentaires.

Le reste (scénario, logique UX, design du chat et des pattes de chat) est 100% fait maison.
