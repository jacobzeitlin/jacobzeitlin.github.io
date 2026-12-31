# Hand anatomy

Interactive 3D hand for iPhone and other phones. Static files, no build step: serve this folder from any path (all links are relative).

- `index.html`, `style.css`, `app.js`: the viewer
- `structures.js`: name, description and related structures for each of the 292 parts, keyed by node name in the model
- `models/hand.glb`: the model, one named node per structure, plus skin and nails
- `vendor/three.min.js`: three.js 0.187.0, only the parts used (made from `source/three-entry.js`)
- `source/`: the scripts that build the model, see [source/README.md](source/README.md)

Preview locally: `python3 -m http.server`, then open http://localhost:8000

House style: American spelling, "long finger" and "small finger" (never middle or little finger), and radial, ulnar, palmar and dorsal for directions.

## The model

| Layer | Parts | Where the shapes come from |
|---|---|---|
| Bones | 33 | Atlas (Z-Anatomy and BodyParts3D), with the wrist repositioned. Sesamoids from Open3DModel |
| Muscles | 32 | Atlas, refitted. Palmaris brevis modeled for this app |
| Tendons | 66 | Atlas, refitted, with the FDS division remodeled. Hoods, lateral bands and juncturae from Open3DModel. Sagittal, triangular and retinacular bands modeled |
| Sheaths | 55 | Pulleys, synovial sheaths, retinacula and fascial bands modeled. Palmar aponeurosis from the atlas |
| Ligaments | 106 | Finger, thumb and wrist ligaments modeled. Metacarpal ligaments from Open3DModel. Pisiform ligaments from the atlas |

"Modeled" means built on this hand's bones and tendons from published descriptions, which the app's About panel links. Those shapes have not been checked against a specimen.

Each node in the GLB carries `extras`: `layer`, `by` (`atlas`, `o3` or `model`) and `view`, the turn in degrees about the long axis that shows it best (0 is palmar, 180 dorsal). Positions are in units of 10 mm: x radial, y distal, z palmar.

Not included: arteries, veins, nerves, joint capsules, Cleland's and Grayson's ligaments, and some smaller or variable ligaments. The atlas's skin creases were smoothed away.

## Licenses

- `models/hand.glb` is licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Anyone who changes and shares it must use the same license and keep these credits. It is adapted from:
  - [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn, Marcin Zielinski), revision `eac6a02`, retrieved 31 December 2026, CC BY-SA 4.0
  - [Open3DModel](https://anatomytool.org/open3dmodel) (Leiden University Medical Center and partners), CC BY-SA 4.0. Its muscle textures are based on non-commercial work and are not used here.
  - BodyParts3D, © The Database Center for Life Science, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
  - Changes: right hand extracted, wrist repositioned, tendons and muscles refitted, new structures added, surfaces simplified and recolored
- three.js is MIT licensed, see `vendor/three-LICENSE.txt`.
