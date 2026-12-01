# Parametric pipeline-restriction meshing with OpenFOAM

**Status: geometry generation and mesh quality verification only.** This repository reproduces a 3D, concentric pipe-restriction geometry using Python and OpenFOAM `blockMesh`, and records mesh-quality checks from OpenFOAM v13. It does **not** present a computed flow field, pressure-drop prediction, mesh-convergence study or experimental CFD validation.

## What was completed

- Parameterized an idealized straight pipe with a concentric abrupt throat, using experimental dimensions transcribed from Yang et al. (2019), Table 4, case D1. This is **not** a reproduction of the paper's separately described 4-inch CFD geometry or its full laboratory rig.
- Created a conformal 23-block, full-3D all-hexahedral mesh with Python-generated `blockMeshDict`.
- Executed OpenFOAM v13 `blockMesh` and `checkMesh -allTopology -allGeometry` on the coarse case (archived logs, November 24, 2026).
- Passed **`Mesh OK`** with **172,480 hexahedral cells**, maximum non-orthogonality **28.9926°**, maximum skewness **1.27755**, and one connected region.
- Verified the geometry generator's source dimensions, block interfaces and parameterization with automated Python tests.

Passing `checkMesh` establishes that the generated mesh passed the reported topological and geometric checks. **It does not establish mesh adequacy for any particular CFD solution.**

## Geometry

| Parameter | Case D1 |
| --- | ---: |
| Main inner diameter | 0.01905 m |
| Restriction inner diameter | 0.01270 m |
| Pipe length | 2.032 m |
| Restriction starts at | 0.381 m |
| Restriction length | 0.2032 m |
| Restriction ends at | 0.5842 m |

The values originate from the paper's *experimental* geometry; transition details and instrument locations remain unresolved. See [`docs/phase1_mesh.md`](docs/phase1_mesh.md) and [`docs/source_register.md`](docs/source_register.md).

![Restriction geometry overview](docs/yang_d1_geometry.png)

## Reproduce

**Dependencies:** Python 3 (standard library only) and OpenFOAM v13 on Linux for actual meshing/verification.

From the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 src/generate_yang_mesh.py --case D1 --resolution coarse
```

Load your installed OpenFOAM environment, then:

```bash
cd yang_d1
bash run_mesh.sh
```

The script writes `yang_d1/log.blockMesh` and `yang_d1/log.checkMesh` and regenerates `yang_d1/constant/polyMesh/`. Compare the output against the archival evidence in `yang_d1/evidence/`. The `medium` mesh option exists in the generator, but a medium-resolution OpenFOAM mesh verification and grid-convergence study are **not** claimed.

## Directory structure

```text
src/generate_yang_mesh.py       Parametric O-grid mesh generator
data/yang_2019_table4.csv       Transcribed reference geometry cases
tests/test_mesh_generator.py   Python geometry and mesh-generation tests
yang_d1/system/               Reproducible OpenFOAM mesh dictionaries
yang_d1/run_mesh.sh            Runs blockMesh and checkMesh
yang_d1/evidence/              Archived OpenFOAM verification logs
yang_d1/geometry_metadata.json Generated case metadata
docs/                           Methodology, provenance and figure
```

## Verification boundaries and outstanding work

- No flow solver, boundary-condition setup for a solved flow field, turbulence analysis, or pressure-drop result has been verified.
- No mesh independence or discretization-error estimation has been performed.
- Pressure-tap positions, actual fittings, fluid properties and pipe roughness have not been reconstructed sufficiently for experimental pressure-drop validation.
- This repository is **independent of any OpenModelica/CODESYS/PLC project** and makes no claim of CFD-informed control design.

## Reference

L. Yang et al., *Detection of pipeline blockage using lab experiment and computational fluid dynamic simulation*, Journal of Petroleum Science and Engineering, vol. 183, 106421 (2019). DOI: [10.1016/j.petrol.2019.106421](https://doi.org/10.1016/j.petrol.2019.106421).

Only a small set of numerical values is transcribed for reproducibility; the source paper is not included. No software license has been chosen; add one only after reviewing the rights for all included materials.
