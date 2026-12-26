# Cuisine Aube — site 3D

Site statique de 14 pages, déployé par Vercel à chaque push sur `main` : https://cuisine-aube-3d.vercel.app

| Dossier | Contenu |
| --- | --- |
| `index.html`, `3d*.html`, `realisations.html`… | Les pages, déjà générées |
| `site.js`, `site.css` | Animations de texte et d'éléments, transitions entre les pages, menu |
| `relight.js` | Rendus Cycles découpés par groupe de lumière : on allume, on change la température, la caméra avance |
| `viewer.js` | Les cuisines en 3D temps réel (WebGL2) : montage au défilement, puis visite libre |
| `film.js` | Le film de l'accueil (three.js) |
| `cinema.js` | La séquence en relief des vraies cuisines |
| `k/` | Un sous-dossier par cuisine 3D, `k/t/` pour les matières |
| `photos/`, `cine/`, `depth/`, `tex/` | Photos, plein écran, cartes de profondeur, textures du film |
| `source/` | Le générateur (`src/build.py`, `content.py`) et la chaîne Blender (`blender/`). Non servi par Vercel |

## Modifier un texte

1. Changer le texte dans `source/src/content.py` ou `source/src/build.py`.
2. `python3 build.py` régénère les pages, `python3 deploy.py` prépare le dépôt (adapter les chemins en tête de fichier).
3. Commit et push : Vercel met le site à jour.

Le rendu de chaque cuisine (poids des lumières, exposition, place du nom) se règle dans la table `S` de `source/src/kdata.py`.

Conçu et réalisé par [Cherry Tech & Design](https://cherrytd.com).
