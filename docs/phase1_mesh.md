# Phase 1A — Parametric 3D Yang D1 mesh (OpenFOAM v13)

## Purpose and evidence status

**Source:** Yang et al. (2019), *Journal of Petroleum Science and Engineering*, DOI 10.1016/j.petrol.2019.106421, **Table 4, diameter-group case 1** (and corresponding Tables 1–3). This is the laboratory pipe, **not** the conflicting 4-inch CFD geometry described elsewhere in the paper.

The model is an **idealized straight circular water pipe with an abrupt concentric reduced-diameter section**. The published equipment also includes a laboratory flow loop, and the precise pressure-tap locations are not known. This mesh is therefore a geometric first step, **not yet a validated physical model**. The 5,340 Pa measurement is an assembly measurement, not automatically the loss between CFD inlet and outlet planes.

| Input | Value | Evidence |
|---|---:|---|
| Main internal diameter | 0.01905 m | Experimental Table 4 |
| Total model length | 2.032 m | Experimental Table 4 |
| Constriction internal diameter | 0.01270 m | Experimental Table 4 |
| Constriction axial length | 0.20320 m | Experimental Table 4 |
| Constriction starts at | 0.38100 m | Experimental Table 4 |
| Nominal flow | 2.7 US gal/min = 0.00017034 m³/s | Experimental Section 4.3 |
| Measured assembly pressure drop | 5,340 Pa | Experimental Table 4 |
| Center-square and O-grid design | Scripted; **not published geometry** | This project |
| Water rho, mu, pipe roughness | **Not fixed from published measurement** | Pending |
| Pressure-tap axial locations | **Unknown** | Pending |

The restriction starts at `z=0.3810 m` and ends at `z=0.5842 m`. The domain ends at `z=2.032 m`.

## Generated mesh structure

The mesh is a full 3D conformal all-hex O-grid with 23 blocks: 9 upstream, 5 in the throat, and 9 downstream. The outer annular blocks stop/start at the abrupt contraction/expansion, creating flat step faces. Four quarter-circle edges per radius per axial station are modeled with `arc` edges; block interfaces are conformal.

Patches: `inlet`, `outlet` and `walls` (the latter assigned by `defaultPatch`). Wall includes the pipe wall, the throat wall, and abrupt shoulder faces. **No symmetry or axisymmetric wedge approximation.**

## How to run

**Generate in Windows PowerShell (no OpenFOAM required):**

```powershell
python src/generate_yang_mesh.py --case D1 --resolution coarse
python -m unittest discover -s tests -v
```

**Then from Ubuntu / WSL**, open the project directory in its Linux mount (e.g. `cd /path/to/repo/cfd/yang_d1`), load OpenFOAM v13 if needed, and run:

```bash
source /opt/openfoam13/etc/bashrc  # if not already loaded and if installed here
./run_mesh.sh
```

`run_mesh.sh` runs `blockMesh` and `checkMesh -allTopology -allGeometry`, producing local `log.blockMesh` and `log.checkMesh`. The archived evidence logs are preserved separately in `yang_d1/evidence/`. Do **not** start a flow solver unless `checkMesh` reports a valid mesh.

Open in ParaView (if installed): `paraFoam` or `touch yang_d1.foam && paraview yang_d1.foam`, then show `Surface With Edges` and use a `Slice` filter.

**Resolution:** `coarse` is a smoke-test mesh (172,480 nominal cells); `medium` increases cell count for a subsequent spatial-resolution check. These two meshes alone are not a complete grid-convergence study. Their exact adequacy must be assessed using `checkMesh`, wall treatment, pressure loss, and further grid levels if necessary.

## Checks included and checks still required

**Automated (Python):** source dimensions, case parameterization, positive block orientation, internal-face pairing, external patch membership, positive dimensions, nominal cell counts.

**Executed in the supplied evidence:** OpenFOAM v13 `blockMesh` and `checkMesh -allTopology -allGeometry` generated and checked the coarse 172,480-cell case on 2026-11-24. The committed `yang_d1/evidence/log.checkMesh` reports `Mesh OK`. Reproduction on a separate environment remains to be independently verified.

**Later:** solver case setup, turbulence and wall treatment, boundary-condition/pressure reference definition, mesh convergence, comparison against experimental measurement, sensitivity to unknown pressure-tap positions.

## Original equipment versus our model

The authors' experimental apparatus includes fittings, pressure transmitters, a modified TecQuipment loop and a hydraulic bench. A straight idealized pipe does not contain their full hydraulic assembly. A mismatch with the 5,340 Pa reference therefore has multiple possible causes beyond CFD numerical error.
