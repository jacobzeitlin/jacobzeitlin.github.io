# Hand anatomy

Interactive 3D hand for iPhone and other phones. Static files, no build step: serve this folder from any path (all links are relative).

- `index.html`, `style.css`, `app.js`: the viewer
- `structures.js`: name, description and related structures for each of the 578 parts, keyed by node name in the model
- `views.js`: the regions, the ready-made views, and the links between muscles and nerves
- `models/hand.glb`: the model, one named node per structure, plus the skin
- `vendor/three.min.js`: three.js 0.187.0, only the parts used (made from `source/three-entry.js`)
- `source/`: the scripts that build the model, see [source/README.md](source/README.md)

Preview locally: `python3 -m http.server`, then open http://localhost:8000

House style: American spelling, "long finger" and "small finger" (never middle or little finger), and radial, ulnar, palmar and dorsal for directions.

## The model

| Layer | Parts | Where the shapes come from |
|---|---|---|
| Landmarks | 31 | Creases, reference lines, points that can be felt and the anatomic snuffbox, drawn on this hand's skin, and the watershed line on the radius |
| Nails | 40 | Eight parts per digit, modeled |
| Nerves | 39 | Modeled |
| Arteries | 38 | Modeled |
| Veins | 26 | Modeled |
| Bones | 34 | Atlas (Z-Anatomy and BodyParts3D), with the wrist repositioned. Sesamoids from Open3DModel, except the one at the thumb IP joint, which is modeled |
| Muscles | 32 | Atlas, refitted. Palmar interossei from Open3DModel. Palmaris brevis modeled for this app |
| Tendons | 51 | Atlas, refitted, with the FDS division remodeled, the terminal extensor and FDP insertions corrected, and the first three extensor compartments put in their places on the radius. Hoods, lateral bands and juncturae from Open3DModel. Sagittal bands, the adductor aponeurosis and the slip of APL to the trapezium modeled |
| Sheaths | 54 | Pulleys, synovial sheaths and vincula, modeled |
| Flexor zones | 34 | Clear sleeves over the flexor tendons, modeled: seven for each finger, three for the thumb, and zones 3 to 5 |
| Fascia | 16 | Palmar aponeurosis from the atlas. Its transverse fibers, the septa of Legueu and Juvara, the extensor retinaculum with its septa and deep layer, the thin parts of the flexor retinaculum, and the pulp septa modeled |
| Spaces | 12 | Deep spaces of the hand, carpal tunnel, ulnar tunnel zones and space of Poirier, modeled. They fill the gap between their walls and are drawn slightly open |
| Ligaments | 155 | Finger, thumb, wrist, web and skin ligaments, the transverse carpal ligament and the ligaments of the extensor mechanism modeled. Metacarpal and pisotriquetral ligaments from Open3DModel. Pisohamate and pisometacarpal ligaments from the atlas |
| Capsules | 16 | Open3DModel. Thumb base modeled |

"Modeled" means built on this hand's bones and tendons from published descriptions, which the app's About panel links. Those shapes have not been checked against a specimen.

Each node in the GLB carries `extras`: `layer`, `by` (`atlas`, `o3` or `model`) and `view`, the turn in degrees about the long axis that shows it best (0 is palmar, 180 dorsal). Once the root node's scale is applied, one unit is 100 mm: x radial, y distal, z palmar.

Nerves, arteries and veins are routed on this hand rather than copied from Open3DModel, whose palmar arches lie about 11 to 15 mm proximal to published averages ([McLean 2008](https://doi.org/10.1097/01.prs.0000293863.45614.f9)).

Not included: lymphatics, the smallest vessels and nerve branches, and anatomic variants. The atlas's own skin creases were smoothed away; the named ones are drawn as landmarks.

## Licenses

- `models/hand.glb` is licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Anyone who changes and shares it must use the same license and keep these credits. It is adapted from:
  - [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn, Marcin Zielinski), revision `eac6a02`, retrieved 31 December 2026, CC BY-SA 4.0
  - [Open3DModel](https://anatomytool.org/open3dmodel) (Leiden University Medical Center and partners), CC BY-SA 4.0. Its muscle textures are based on non-commercial work and are not used here.
  - BodyParts3D, © The Database Center for Life Science, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
  - Changes: right hand extracted, wrist repositioned, tendons and muscles refitted, new structures added, nails replaced, surfaces simplified and recolored
- three.js is MIT licensed, see `vendor/three-LICENSE.txt`.
