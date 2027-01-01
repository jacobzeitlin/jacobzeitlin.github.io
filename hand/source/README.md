# Building the model

`build.sh` turns three sources into `../models/hand.glb`. It takes about five minutes on four cores and needs Python with `numpy`, `scipy`, `trimesh` 5, `fast-simplification` and `scikit-image`. The two extract steps also need `bpy` (Blender as a Python module).

## What to download first

Put these in `work/in/` (or set `HAND_WORK` to another folder). `work/` is ignored by git.

1. **Z-Anatomy** `Startup.blend`, [revision `eac6a02`](https://github.com/Z-Anatomy/Models-of-human-anatomy). Then run
   `python atlas_extract.py Startup.blend work/in/za.pkl` and `python skin_extract.py Startup.blend work/in/skin_raw.pkl`
2. **BodyParts3D** STL files named in `parts_list.py`, from [this mirror](https://github.com/Kevin-Mattheus-Moerman/BodyParts3D) at commit `2c83c69`, into `work/in/stl/`. These are the same shapes as the Z-Anatomy bones and muscles, at higher resolution.
3. **Open3DModel** hand, fitted to the same bones: `musculoskeletal.glb` and `bones_for_reference.glb` into `work/in/o3/`. These two files were prepared from the [published hand model](https://anatomytool.org/open3dmodel) and are kept with the project's files, not in this repository.

## Steps

| Script | What it does |
|---|---|
| `muscles.py`, `intrinsic.py` | Forearm and hand muscles and tendons, moved with the wrist correction and lifted off the bones |
| `fit.py`, `tendons.py` | Seats the long tendons in each finger, rebuilds the FDS division (Camper's chiasm), puts the first three extensor compartments in order on the radius, adds the slips of EDM and APL, and builds palmaris longus and the palmar aponeurosis |
| `dparts.py` | Pulleys, digital sheaths, volar plates, collateral ligaments, sagittal bands |
| `wrist.py` | Carpal, radiocarpal, ulnocarpal, distal radioulnar and thumb CMC ligaments |
| `sheaths.py` | Retinacula, bursae and extensor compartment sheaths |
| `hoods.py` | Extensor hoods, lateral bands, triangular and retinacular ligaments, juncturae |
| `extras.py` | Metacarpal ligaments, sesamoids, palmaris brevis, natatory ligament, transverse palmar fibers |
| `tidy.py` | Tucks the intrinsic tendons under the hoods, and corrects where the terminal extensor tendon and FDP insert |
| `skin.py` | Moves the skin with the wrist and eases it outward so that nothing pokes through |
| `nerves.py`, `arteries.py`, `veins.py` | Routes each nerve and vessel through points set on this hand, keeping clear of what was placed before it |
| `nails.py` | Nail plate, lunula, matrix, folds, hyponychium, pulp septa, and the skin around the nail |
| `small.py` | Joint capsules, Cleland's and Grayson's ligaments, vincula, checkreins, interosseous membrane and other small ligaments |
| `marks.py` | Creases, Kaplan's cardinal line, finger lines, points that can be felt; prints the distances quoted in `structures.js` |
| `spaces.py` | Deep spaces, tunnels, flexor tendon zones, palm and retinaculum septa, the thin parts of the flexor retinaculum, the thumb IP sesamoid and the watershed line |
| `assemble.py` | Simplifies, colors and writes the GLB (surface change under 0.15 mm) |
| `views.py` | Finds the best viewing angle for each structure; `assemble.py` then runs again to store it |

`base.py`, `shape.py`, `finger.py`, `digits.py`, `o3.py`, `around.py`, `route.py` and `allparts.py` are shared code. The `SHOWN` table in `allparts.py` sets which layer a structure appears in when that differs from the one it was built with; `../structures.js` must agree. `check_nv.py` lists where nerves and vessels touch other structures. `measure.py` compares the finished parts with published distances and lists those outside the published range. Lengths are in millimeters: x radial, y distal, z palmar.

## Wrist correction

Z-Anatomy and BodyParts3D place the whole hand about 6 mm too far toward the ulna. `transforms.json` holds the matrix that moves everything from the carpus outward. It was fitted to published normal values:

| Measure | Atlas | Corrected | Normal |
|---|---|---|---|
| Carpal-ulnar distance ratio | 0.21 | 0.29 | 0.30, Foteva 2010 (PMID 21258280) |
| Lunate not covered by the radius | 76% | 36% | mean 35%, range 8 to 49%, [Wu 2013](https://doi.org/10.1142/S021881041350038X) |
| Closest point, lunate to radius | 4.4 mm | 1.6 mm | |

The corrected hand rests in about 11 degrees of ulnar deviation.

`three-entry.js` lists the parts of three.js that `../vendor/three.min.js` was bundled from.
