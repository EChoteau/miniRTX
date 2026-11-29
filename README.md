# miniRTX

Mini ray tracer pédagogique en C++17 : rayons primaires, intersections, modèle de
Phong, ombres, réflexions récursives, anti-aliasing et rendu par tuiles.

## Construction

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DRT_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

Le moteur ne dépend que de la STL. GoogleTest est téléchargé par CMake uniquement
pour les tests. `RT_BUILD_TESTS=ON` garantit que la cible `raytracer_tests` est
configurée. Après une configuration précédente avec les tests désactivés,
relancez la commande CMake ci-dessus avant de compiler. Pour un build de
développement, remplacez `Release` par `Debug`.

Pour compiler uniquement les tests et les lancer :

```bash
cmake --build build --target raytracer_tests
ctest --test-dir build --output-on-failure
```

## Utilisation

```bash
./build/raytracer scenes/demo.scene -w 800 -h 450 -s 16 -d 5 -t 8
```

Options : `-o` sortie PPM (`out/output.ppm` par défaut), `-w` largeur, `-h`
hauteur (et non l'aide), `-s` échantillons par pixel, `-d` profondeur maximale,
`-t` nombre de threads. L'aide est demandée uniquement avec `--help`.
Une barre de progression du rendu s'affiche dans le terminal.

## Benchmark

Après la construction, lancer `./build/raytracer_benchmark` pour mesurer le
rendu de `scenes/demo.scene` avec 1, 2, 4 et 8 threads. Le programme échauffe
chaque configuration, vérifie que les images sont identiques et affiche la
médiane de trois mesures ainsi que le speedup par rapport à un thread.

## Scripts de rendu

Après avoir construit le projet, les deux scripts suivants peuvent être lancés
depuis la racine :

- `./tests/render_scenes.sh [largeur] [hauteur] [samples] [threads]`
  rend `scenes/demo.scene` puis toutes les scènes de `scenes/tests/` dans
  `out/`. Le couloir de miroirs est rendu avec une profondeur de 1 et de 10.
  Les valeurs par défaut sont `640 x 360`, `8` échantillons par pixel et tous
  les cœurs disponibles. Le script affiche les temps de rendu et le nombre
  d'échecs.

- `./tests/render_progression.sh [largeur] [hauteur] [threads]`
  rend les neuf étapes de `scenes/progression/` dans `out/progression/`, avec
  une légende pour chaque résultat. Les valeurs par défaut sont `640 x 360`
  et tous les cœurs disponibles.

Les scripts produisent les images `.ppm` dans `out/` ou `out/progression/`.
ImageMagick est utilisé automatiquement, lorsqu'il est installé, pour générer
aussi des fichiers `.png`, ainsi qu'une planche `out/progression/planche.png`
pour les rendus de progression.

## Voir l'image

Un fichier `.ppm` peut être ouvert avec GIMP, IrfanView, l'extension VS Code
« PBM/PPM viewer », ou converti avec ImageMagick : 

```bash
convert out/output.ppm out/output.png
```

## Format de scène

Une directive par ligne ; `#` introduit un commentaire et les lignes vides sont ignorées :

```text
camera <px> <py> <pz> <lx> <ly> <lz> <fovDeg>
background <r> <g> <b>
material <name> <r> <g> <b> <ambient> <diffuse> <specular> <shininess> <reflectivity>
light <x> <y> <z> <r> <g> <b> <intensity>
sphere <cx> <cy> <cz> <radius> <materialName>
plane <px> <py> <pz> <nx> <ny> <nz> <materialName>
triangle <x1> <y1> <z1> <x2> <y2> <z2> <x3> <y3> <z3> <materialName>
```

## Répartition

- **Personne A : Ewenn** : algèbre vectorielle, rayons, intersections et caméra.
- **Personne B : Emilien** : matériaux, éclairage Phong, ombres et réflexions.
- **Personne C : Eliot** : parsing, image, rendu multithreadé, CLI et benchmark.

## Milestones

- [x] M1 : image de fond en dégradé
- [x] M2 : première sphère visible
- [x] M3 : Phong + ombres
- [x] M4 : réflexions
- [x] M5 : multithread + benchmark

Extensions possibles (non codées ici) : BVH, fichiers `.obj`, textures, depth of
field, réfraction/verre et export PNG.
