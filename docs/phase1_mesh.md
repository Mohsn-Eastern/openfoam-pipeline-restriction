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


## Original equipment versus our model

The authors' experimental apparatus includes fittings, pressure transmitters, a modified TecQuipment loop and a hydraulic bench. A straight idealized pipe does not contain their full hydraulic assembly. A mismatch with the 5,340 Pa reference therefore has multiple possible causes beyond CFD numerical error.
