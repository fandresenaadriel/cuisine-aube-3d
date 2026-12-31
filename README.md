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
| `photos/`, `cine/`, `relief/`, `tex/` | Photos, plein écran, cartes de profondeur, textures du film |
| `source/` | Le générateur (`src/build.py`, `content.py`) et la chaîne Blender (`blender/`). Non servi par Vercel |

## Modifier un texte

1. Changer le texte dans `source/src/content.py` ou `source/src/build.py`.
2. `python3 build.py` régénère les pages, `python3 deploy.py` prépare le dépôt (adapter les chemins en tête de fichier).
3. Commit et push : Vercel met le site à jour.

Le film de l'accueil garde ses textes dans `source/film_v10/index.html`, et les étapes du montage dans `source/src/phases.json`.

## Régler une cuisine 3D

Le rendu (poids des lumières, exposition, place du nom) se règle dans `source/src/kdata.json` ; `affiches.py <nom>` recalcule ensuite son image fixe et sa vignette.

`kdata.py`, `posters.py`, `assets.py`, `photos.py` et `tiles.py` partent des fichiers de rendu d'origine, qui ne sont pas dans ce dépôt : ne pas les relancer sans eux, ils effaceraient les retouches ci-dessous.

| Script | Ce qu'il corrige sur les fichiers déjà exportés |
| --- | --- |
| `pierres.py` | Quartz, quartz noir et pierre dorée raccordables, sans motif en miroir |
| `repare.py` | Clair : petit appareil qui flottait ; Quartz : coin de comptoir manquant |
| `modele.py`, `lum.py` | Mêmes corrections dans les modèles 3D, fenêtre d'Onyx, tuyaux de Ligne, taches de lumière au bord des murs, plafonds en pente |
| `planlabels.py` | Noms écrits en grand sur les plans vus du dessus (`r3m.webp`) |
| `planex.py` | Le plan d'exemple de la page Méthode, tracé d'après le modèle Noyer |
| `cadrage.py` | Vues coupées dans les galeries |
| `affiches.py` | Images fixes recalculées à partir des couches de lumière |
| `profondeur.py` | Cartes de relief des photos plein écran |
| `nettoie.py` | Retrait d'objets encombrants sur deux photos |
| `teintes.py`, `ilotvert.py` | Couleur et recadrage de photos d'un même projet ; rien n'y est ajouté ni effacé |
| `veines.py` | Quartz : la veine en forme de flèche à gauche de la fenêtre, la planche qui flottait sur la vue de face ; Ligne : vue de face recadrée |
| `vignettes.py` | Petites photos de l'en-tête de Réalisations ; reflet du photographe effacé dans la fenêtre, chez Caroline |
| `coins.py` | Petites pièces restées toutes noires dans les rendus (coins de fenêtres, bouts de rails, chants d'étagère, fond du coin café d'Arche, verres des vitrines), planche qui flottait sur le mur de la cuisinière de Quartz, marbre noir de Forêt. À lancer après `repare.py`, `cadrage.py` et `veines.py` |
| `relief_caroline.py` | La photo plein écran de Chez Caroline (coin de la cuisinière) et sa carte de relief, tracée à la main |
| `partage.py` | Icône de l'onglet du navigateur, et une image de partage par page (`og/`, pour Facebook, Messenger, LinkedIn) |
| `echantillons.py` | Échantillons « Les matériaux de cette cuisine » : bois des poutres, lames de chêne, quartz noir (photo réelle), marbre noir. À relancer après `modele.py` |

Un nouveau rendu depuis Blender devra reprendre ces corrections.

Conçu et réalisé par [Cherry Tech & Design](https://cherrytd.com).
