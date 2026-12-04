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
| Diameter ratio, $d/D$ | 0.6667 |
| Area ratio, $A_2/A_1$ | 0.4444 |
| Flow direction | Positive z-axis |

The restriction occupies:

$$0.381 \leq z \leq 0.5842\ \text{m}$$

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

$$U_{\mathrm{in}} = \frac{Q}{A} = \frac{4Q}{\pi D^2}$$

Using the specified volumetric flow rate and pipe diameter:

$$U_{\mathrm{in}} \approx 0.59765\ \mathrm{m/s}$$

### Restriction Velocity

Assuming incompressible flow and conservation of volumetric flow rate:

$$U_{\mathrm{throat}} = \frac{4Q}{\pi d^2}$$

Therefore:

$$U_{\mathrm{throat}} \approx 1.3447\ \mathrm{m/s}$$

This is a nominal cross-sectional mean velocity estimated from continuity, not a CFD-predicted maximum local velocity.

### Reynolds Number

The Reynolds number is calculated using:

$$Re = \frac{UD}{\nu}$$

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

$$\nabla \cdot \mathbf{U} = 0$$

where:

- $\mathbf{U}$ is the mean velocity vector.

### Momentum Equation

The mean momentum equation can be expressed as:

$$\rho(\mathbf{U} \cdot \nabla)\mathbf{U} = -\nabla P + \nabla \cdot [2(\mu + \mu_t)\mathbf{S}]$$

where:

- $\rho$ is fluid density.
- $P$ is static pressure.
- $\mu$ is molecular dynamic viscosity.
- $\mu_t$ is modeled turbulent dynamic viscosity.
- $\mathbf{S}$ is the mean strain-rate tensor.

### Turbulence Model

The archived CFD configuration specifies the **standard k-epsilon turbulence model**, using transport equations for turbulent kinetic energy $k$ and dissipation rate $\varepsilon$.

The turbulent kinematic viscosity is modeled as:

$$\nu_t = C_\mu \frac{k^2}{\varepsilon}$$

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
