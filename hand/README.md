# Hand anatomy

Interactive 3D hand for iPhone and other phones. Static files, no build step: serve this folder from any path (all links are relative).

- `index.html`, `style.css`, `app.js`: the viewer
- `bones.js`: bone names, positions and neighbours
- `models/hand.glb`: 29 named bones, skin and nails (made by `source/build_model.py`)
- `vendor/three.min.js`: three.js 0.187.0, only the parts used (made from `source/three-entry.js`)

Preview locally: `python3 -m http.server`, then open http://localhost:8000

## Licences

- `models/hand.glb` is adapted from [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn, Marcin Zielinski), revision `eac6a02`, retrieved 31 December 2026, and is licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes: right hand extracted, forearm trimmed, skin regions joined, surfaces smoothed, recoloured. Anyone who changes and shares this model must use the same licence and keep this credit.
- Z-Anatomy is based on BodyParts3D, © The Database Center for Life Science, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- three.js is MIT licensed, see `vendor/three-LICENSE.txt`.
