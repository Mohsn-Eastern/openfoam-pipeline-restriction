# Parametric Pipeline Restriction CFD Using OpenFOAM

**3D geometry generation, structured hexahedral meshing, steady-state RANS simulation, and preliminary CFD post-processing.**

This project investigates incompressible water flow through a concentric pipeline restriction using **OpenFOAM v13**, Python, and ParaView.

The computational geometry is based on experimental dimensions reported by Yang et al. (2019), Table 4, case D1. A parametric Python generator constructs a conformal multi-block mesh using OpenFOAM `blockMesh`.

The workflow includes:

- Parametric 3D restriction geometry generation.
- Structured hexahedral mesh generation and quality verification.
- Steady-state incompressible RANS solver configuration.
- Preliminary CFD pressure-field analysis.
- ParaView visualization and pressure-profile extraction.
- Supporting Python scripts for geometry generation and post-processing.

**Verification status:** Mesh-quality verification was completed successfully. Preliminary CFD pressure profiles and visualization outputs were generated. A complete solution-convergence assessment, formal mesh-independence study, and quantitative experimental validation have not been established.

---

## 1. Geometry

The model represents a straight circular pipeline containing an abrupt, concentric reduced-diameter section.

### Geometric parameters

| Parameter | Value |
|---|---:|
| Main pipe internal diameter | 19.05 mm |
| Restriction internal diameter | 12.70 mm |
| Total pipe length | 2.032 m |
| Restriction start | 0.381 m |
| Restriction length | 0.2032 m |
| Restriction end | 0.5842 m |
| Diameter ratio, d/D | 0.6667 |
| Area ratio, A₂/A₁ | 0.4444 |
| Flow direction | Positive z-axis |

The restriction occupies:

\[
0.381 \leq z \leq 0.5842\ \text{m}
\]

The geometry dimensions were transcribed from the experimental configuration reported in Yang et al. (2019), Table 4, case D1.

The model is an idealized representation of the reported restriction geometry. It does not reproduce the complete laboratory circulation system, all instrument locations, or the paper's separately described 4-inch CFD geometry.

![Pipeline restriction geometry](docs/yang_d1_geometry.png)

---

## 2. Fluid Properties and Operating Conditions

The working fluid is water at a nominal temperature of 20°C.

| Parameter | Value |
|---|---:|
| Fluid | Water |
| Nominal temperature | 20°C |
| Density | 998.2 kg/m³ |
| Kinematic viscosity | 1.004 × 10⁻⁶ m²/s |
| Dynamic viscosity | 1.0022 × 10⁻³ Pa·s |
| Volumetric flow rate | 2.7 US gal/min |
| Volumetric flow rate | 1.70344 × 10⁻⁴ m³/s |
| Mean inlet velocity | 0.59765 m/s |
| Nominal mean throat velocity | 1.3447 m/s |
| Nominal inlet turbulence intensity | 5% |
| Turbulence mixing length | 0.0013335 m |

### Inlet Velocity

The mean inlet velocity is calculated from continuity:

\[
U_{\mathrm{in}}=\frac{Q}{A}
=\frac{4Q}{\pi D^2}
\]

Using the specified volumetric flow rate and pipe diameter:

\[
U_{\mathrm{in}}\approx0.59765\ \mathrm{m/s}
\]

### Restriction Velocity

Assuming incompressible flow and conservation of volumetric flow rate:

\[
U_{\mathrm{throat}}
=\frac{4Q}{\pi d^2}
\]

Therefore:

\[
U_{\mathrm{throat}}\approx1.3447\ \mathrm{m/s}
\]

This is a nominal cross-sectional mean velocity estimated from continuity, not a CFD-predicted maximum local velocity.

### Reynolds Number

The Reynolds number is calculated using:

\[
Re=\frac{UD}{\nu}
\]

Estimated values are:

| Location | Reynolds number |
|---|---:|
| Main pipe | 11,300 |
| Restriction throat | 17,000 |

These estimates indicate a turbulent-flow operating regime for the nominal case.

---

## 3. Governing Equations

The CFD configuration uses the steady-state, incompressible Reynolds-averaged Navier–Stokes (RANS) formulation.

### Continuity Equation

For incompressible flow:

\[
\nabla\cdot\mathbf{U}=0
\]

where:

- \(\mathbf{U}\) is the mean velocity vector.

### Momentum Equation

The mean momentum equation can be expressed as:

\[
\rho(\mathbf{U}\cdot\nabla)\mathbf{U}
=
-\nabla P+
\nabla\cdot[2(\mu+\mu_t)\mathbf{S}]
\]

where:

- \(\rho\) is fluid density.
- \(P\) is static pressure.
- \(\mu\) is molecular dynamic viscosity.
- \(\mu_t\) is modeled turbulent dynamic viscosity.
- \(\mathbf{S}\) is the mean strain-rate tensor.

### Turbulence Model

The archived CFD configuration specifies the **standard k-epsilon turbulence model**, using transport equations for turbulent kinetic energy \(k\) and dissipation rate \(\varepsilon\).

The turbulent kinematic viscosity is modeled as:

\[
\nu_t=C_\mu\frac{k^2}{\varepsilon}
\]

The standard k-epsilon model was selected as a conventional RANS closure for an initial engineering investigation.

Its predictive accuracy for separated flow around the abrupt contraction and expansion has not been independently validated in this project.

---

## 4. Mesh Generation

The geometry is discretized using a parametric Python generator that writes an OpenFOAM `blockMeshDict`.

### Mesh Characteristics

| Parameter | Verified coarse-mesh result |
|---|---:|
| Mesh generator | OpenFOAM `blockMesh` |
| Mesh type | Structured, multi-block |
| Dimensionality | Full 3D |
| Cell topology | Hexahedral |
| Number of blocks | 23 |
| Number of cells | 172,480 |
| Number of points | 178,684 |
| Number of faces | 523,312 |
| Connected mesh regions | 1 |

The mesh uses a conformal multi-block O-grid arrangement.

The block structure includes:

- Nine upstream blocks.
- Five restriction-region blocks.
- Nine downstream blocks.

The boundary patches are:

- `inlet`
- `outlet`
- `walls`

### Mesh Quality Verification

The mesh was generated and checked using OpenFOAM v13.

Commands:

```bash
blockMesh
checkMesh -allTopology -allGeometry
```

Archived mesh-quality results:

| Metric | Result |
|---|---:|
| Maximum non-orthogonality | 28.9926° |
| Average non-orthogonality | 4.98678° |
| Maximum skewness | 1.27755 |
| Maximum aspect ratio | 28.467 |
| Connected regions | 1 |
| `checkMesh` result | **Mesh OK** |

The mesh passed the reported geometric and topological checks.

**Passing `checkMesh` does not establish solution convergence, mesh independence, or physical prediction accuracy.**

---

## 5. CFD Solver Configuration

The archived Phase 1B solver configuration uses OpenFOAM Foundation v13.

| Setting | Configuration |
|---|---|
| Solver framework | `foamRun` |
| Solver module | `incompressibleFluid` |
| Flow assumption | Steady-state |
| Fluid | Incompressible, single-phase water |
| Turbulence treatment | RANS |
| Turbulence model | Standard `kEpsilon` |
| Pressure–velocity coupling | SIMPLE |
| Consistent SIMPLE | Enabled |
| Pressure solver | GAMG |
| Velocity solver | smoothSolver |
| Smoother | symGaussSeidel |
| Maximum configured iterations | 800 |
| Momentum under-relaxation | 0.7 |
| Turbulence under-relaxation | 0.7 |

### Numerical Discretization

| Term | Scheme |
|---|---|
| Gradient | `Gauss linear` |
| Momentum convection | `bounded Gauss linearUpwind grad(U)` |
| Turbulence convection | `bounded Gauss limitedLinear 1` |
| Laplacian | `Gauss linear corrected` |
| Surface-normal gradient | `corrected` |

### Residual-Control Targets

| Field | Configured target |
|---|---:|
| Pressure | 1 × 10⁻⁵ |
| Velocity | 1 × 10⁻⁶ |
| Turbulent kinetic energy | 1 × 10⁻⁶ |
| Turbulence dissipation | 1 × 10⁻⁶ |

These are configured convergence targets. Their presence does not establish that the solver actually reached them.

The output index of a steady-state solver represents an iteration index rather than physical elapsed time.

---

## 6. Boundary Conditions

### Hydraulic Boundary Conditions

| Boundary | Velocity | Pressure |
|---|---|---|
| Inlet | Fixed velocity | Zero gradient |
| Outlet | Zero gradient | Fixed reference pressure |
| Pipe walls | No-slip | Zero gradient |

The imposed inlet velocity is:

```text
U = (0 0 0.597648456) m/s
```

The outlet kinematic pressure reference is:

```text
p = 0 m²/s²
```

For incompressible OpenFOAM solvers using kinematic pressure:

\[
p=\frac{P}{\rho}
\]

Pressure differences are converted to pascals using:

\[
\Delta P=\rho\Delta p
\]

The outlet reference pressure should not be interpreted as zero absolute pressure.

### Turbulence Boundary Conditions

The archived inlet turbulence quantities are:

| Parameter | Value |
|---|---:|
| Turbulent kinetic energy, k | 0.00133943879 m²/s² |
| Turbulence dissipation, epsilon | 0.00604050391 m²/s³ |

Wall functions:

| Field | Boundary condition |
|---|---|
| k | `kqRWallFunction` |
| epsilon | `epsilonWallFunction` |
| Turbulent viscosity | `nutkWallFunction` |

---

## 7. Preliminary CFD Results

The archived work includes preliminary OpenFOAM pressure-field post-processing and extracted flow diagnostics.

Available result categories include:

- Axial static-pressure profiles.
- Pipeline wall-pressure distributions.
- Centerline pressure profiles.
- Restriction-region pressure diagnostics.
- Transverse slice-flow diagnostics.
- Pressure-profile comparisons labeled medium and fine-relaxed.

These results extend the work beyond geometry generation and mesh verification.

However, the complete corresponding solver-output directories and convergence histories are not included in the lightweight repository.

### Pressure Distribution

The post-processing investigates pressure variations across three principal regions:

1. Upstream of the restriction.
2. Through the reduced-diameter throat.
3. Downstream of the abrupt expansion.

The extracted pressure profiles provide preliminary numerical information about the modeled restriction.

### Mesh-Comparison Artifacts

Archived plotting scripts identify two cases:

| Case label | Reported cells | Output index |
|---|---:|---:|
| `medium` | 172,480 | 800 |
| `fine_relaxed` | 582,480 | 1200 |

The 172,480-cell case is labeled `coarse` by the original mesh generator but `medium` in later plotting scripts.

The 582,480-cell count is reported by the plotting script; its complete mesh-quality and solver records have not been independently verified.

These comparisons should not be interpreted as a formal grid-convergence study.

---

## 8. ParaView Visualization

ParaView was used for visualization and post-processing of the archived OpenFOAM results.

The visualization workflow includes:

- Inspection of the three-dimensional restriction geometry.
- Visualization of the computational mesh.
- Examination of pressure fields near the restriction.
- Creation of axial and transverse sections.
- Extraction of pressure-profile data.
- Generation of plots from exported CSV files.

### Axial Sampling Locations

The archived ParaView extraction script uses planes perpendicular to the z-axis.

Sampling locations:

```python
POSITIONS = (
    0.10, 0.30, 0.35, 0.37,
    0.39, 0.45, 0.50, 0.55,
    0.58, 0.60, 0.65, 0.75,
    1.00, 1.50, 1.90
)
```

All locations are measured in meters from the inlet.

### Flow Regions

| Region | Axial coordinate |
|---|---|
| Upstream | 0–0.381 m |
| Restriction | 0.381–0.5842 m |
| Downstream | 0.5842–2.032 m |

The slice-flow diagnostic uses interpolated velocity data. It is not equivalent to a conservative flux evaluation using OpenFOAM face-flux values.





## 8. Verification and Limitations

The project distinguishes between completed verification activities and work that remains unverified.

| Engineering activity | Status |
|---|---|
| Geometry parameterization | Completed |
| Python geometry-generation tests | Passed |
| Structured hexahedral mesh generation | Completed |
| OpenFOAM mesh-quality verification | Passed |
| Steady-state RANS solver configuration | Documented |
| Preliminary CFD pressure post-processing | Available |
| ParaView visualization | Demonstrated |
| Complete solver convergence assessment | Not established |
| Wall y-plus assessment | Not verified |
| Mass-conservation error assessment | Not independently established |
| Formal grid-convergence study | Not established |
| Experimental CFD validation | Not established |

### Engineering Limitations

**1. Geometry idealization**

The simulated pipeline is an idealized concentric abrupt restriction based on selected experimental dimensions. The complete test rig and all experimental instrumentation positions were not reproduced.

**2. Turbulence-model uncertainty**

The standard k-epsilon closure is an engineering approximation. Its accuracy for separated flow near abrupt contractions and expansions has not been quantified.

**3. Mesh verification versus mesh independence**

The successful `checkMesh` result confirms that the mesh passed the reported checks. It does not establish that the mesh adequately resolves the relevant flow structures.

**4. Incomplete convergence evidence**

The archived post-processing results do not include a complete, independently verified solution-convergence record.

**5. Experimental validation**

No quantitative validation against independently matched experimental pressure-drop measurements has been established.

**6. CFD reproducibility**

The mesh-generation workflow is reproducible. Complete reproduction of the archived CFD pressure results requires additional solver-case files and output records.

---

## 12. Reference

L. Yang et al., *Detection of pipeline blockage using lab experiment and computational fluid dynamic simulation*, Journal of Petroleum Science and Engineering, vol. 183, article 106421, 2019.

DOI: [10.1016/j.petrol.2019.106421](https://doi.org/10.1016/j.petrol.2019.106421)

The experimental geometry parameters were transcribed for engineering reproduction and documentation. The original paper is not redistributed.

---

## Project Scope

This repository demonstrates a reproducible OpenFOAM geometry and meshing workflow, supported by archived mesh-quality verification and preliminary CFD post-processing.

**It is not presented as an experimentally validated CFD model or a completed industrial pipeline-design assessment.**

No software license has been selected. Redistribution and reuse permissions should be reviewed before adding a license.
