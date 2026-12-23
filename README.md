# Vortex 92 · Can a slice estimate hide a missing face?

One wheel has a missing triangle. Its twin has a patch. In one Bambu Studio run both showed **60 layers and 28.75 g**. Can you tell which opening to close before you read the answer?

[Try the wheel challenge](https://teeli.net/labs/vortex-92?utm_source=github&utm_medium=referral&utm_campaign=vortex92) or run the independent check below.

## Repeat the check

Save the [two original STLs in their practice ZIP](https://teeli.net/blog/vortex-92-repair.zip) next to this script. Keep the archive intact. The verifier uses the Python standard library, reads the two meshes in memory and makes no network calls.

    python verify.py vortex-92-repair.zip

Compare the JSON output to [results.json](results.json). To exercise the checks for duplicate faces, reordered corners and invalid archives, run the tests in the same folder.

    python -m unittest -v

| Measurement | Gap | Patched |
| --- | ---: | ---: |
| Triangles | 41,915 | 41,916 |
| Edges used by exactly one face | 3 | 0 |
| Bambu Studio estimated weight | 28.75 g | 28.75 g |

The added triangle covers 30.33 mm² at 1 mm per STL unit. Its three sides match the original exposed edges. A through-hole with a complete inside wall has no exposed edges. Check the six curved slots, six mounting holes and the bore in your slicer.

## Try a different slicer

Open the STLs separately. Use the same orientation, scale, machine and profile. Record the warning before and after any automatic repair. Save the top layer preview from each file. Use [comparison.csv](comparison.csv) for your own observations.

The reference estimates come from the practice archive. The verifier only measures geometry. Bambu Studio 2.9.2.65 used an X1 Carbon with a 0.4 mm nozzle, 0.20 mm Standard, Bambu PLA Basic, 15% grid infill, two walls and supports off. No physical print was tested. The same weight cannot establish identical toolpaths or fit.

## Scope

Only the exact original ZIP is accepted. The verifier checks its SHA-256 before parsing STL data. It ignores triangle winding, keeps repeated faces and uses exact coordinates. It does not test for self-intersections, reversed normals or material strength.

TEELI created this exercise. This repository contains the verifier and results. The original practice files are hosted separately.
