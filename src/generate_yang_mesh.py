"""Generate conformal 3D O-grid blockMesh for Yang et al. (2019), Table 4.

This is a *straight-pipe idealization* with abrupt axisymmetric restriction.
It does not reproduce experimental fittings, tap locations, or entire rig.
Requires standard Python only; command: python src/generate_yang_mesh.py
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "yang_2019_table4.csv"
CASE = ROOT / "yang_d1"
INCH = 0.0254


def load_case(case_id: str):
    with CSV.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row["case_id"] == case_id:
                return row
    raise ValueError(f"Unknown case id {case_id!r}")


def generate(case_id="D1", out_dir=None, resolution="coarse"):
    row = load_case(case_id)
    D = float(row["pipe_diameter_in"]) * INCH
    d = float(row["restriction_diameter_in"]) * INCH
    L = float(row["pipe_length_in"]) * INCH
    z_a = float(row["restriction_start_in"]) * INCH
    z_b = z_a + float(row["restriction_length_in"]) * INCH
    if not (0 < d < D and 0 < z_a < z_b < L):
        raise ValueError("Expected 0 < restriction diameter < pipe diameter and 0 < z_a < z_b < L")
    r = d/2
    R = D/2
    a = 0.4*r  # square half-width; mapped O-grid internal design decision
    zs = [0.0, z_a, z_b, L]
    if resolution == "coarse":
        ncore, nrad1, nrad2, nz = 8, 8, 8, [60, 35, 220]
    elif resolution == "medium":
        ncore, nrad1, nrad2, nz = 12, 12, 12, [90, 53, 330]
    else:
        raise ValueError("resolution must be coarse or medium")
    dest = Path(out_dir) if out_dir else CASE
    system = dest / "system"
    system.mkdir(parents=True, exist_ok=True)
    vertices = []
    planes = []
    for z in zs:
        ids = {"square": [], "inner": [], "outer": []}
        for x,y in [(-a,-a),(a,-a),(a,a),(-a,a)]:
            ids["square"].append(len(vertices)); vertices.append((x,y,z))
        for rad,key in [(r,"inner"),(R,"outer")]:
            for angle in [225,315,45,135]:
                t = math.radians(angle)
                ids[key].append(len(vertices))
                vertices.append((rad*math.cos(t), rad*math.sin(t), z))
        planes.append(ids)

    def cross_section(p,region,i=0):
        if region == "center": return p["square"]
        if region == "inner":
            j=(i+1)%4
            return [p["square"][j],p["square"][i],p["inner"][i],p["inner"][j]]
        if region == "outer":
            j=(i+1)%4
            return [p["inner"][j],p["inner"][i],p["outer"][i],p["outer"][j]]
        raise ValueError(region)

    blocks = []
    for k in range(3):
        for region in ("center", "inner", "outer"):
            if region == "outer" and k == 1:
                continue  # outer annulus missing through the restriction
            for i in range(4 if region != "center" else 1):
                low = cross_section(planes[k],region,i)
                high = cross_section(planes[k+1],region,i)
                cells = (ncore,ncore,nz[k]) if region=="center" else (ncore,nrad1 if region=="inner" else nrad2,nz[k])
                blocks.append({"name": f"{region}_{k}_{i}","ids":low+high,"cells":cells,"region":region,"zone":k})

    arcs=[]
    for k,ids in enumerate(planes):
        for key,rad in [("inner",r),("outer",R)]:
            for i in range(4):
                j = (i+1)%4
                angle=math.radians(225+90*i+45)
                arcs.append((ids[key][i],ids[key][j],(rad*math.cos(angle),rad*math.sin(angle),zs[k])))

    # End patches: each cross section has 9 conformal block faces.
    # Faces omitted from patches are assigned to defaultPatch (wall).
    faces_inlet=[]; faces_outlet=[]
    for region in ("center","inner","outer"):
        for i in range(4 if region!="center" else 1):
            faces_inlet.append(list(reversed(cross_section(planes[0],region,i))))
            faces_outlet.append(cross_section(planes[3],region,i))

    # Topological consistency: each internal face must occur twice, other faces once.
    allfaces=Counter()
    def faces_of(v):
        return [v[:4], v[4:], [v[0],v[1],v[5],v[4]], [v[1],v[2],v[6],v[5]],
                [v[2],v[3],v[7],v[6]], [v[3],v[0],v[4],v[7]]]
    for b in blocks:
        for face in faces_of(b["ids"]): allfaces[tuple(sorted(face))]+=1
    if not all(1<=n<=2 for n in allfaces.values()):
        raise ValueError("Non-manifold block topology")
    for face in faces_inlet+faces_outlet:
        if allfaces[tuple(sorted(face))]!=1:
            raise ValueError("Patch not on external boundary")
    extfaces={face for face,n in allfaces.items() if n==1}
    patchfaces={tuple(sorted(f)) for f in faces_inlet+faces_outlet}
    if not patchfaces <= extfaces:
        raise ValueError("Invalid external patch")

    # Signed determinant of local edges: orientation must be positive.
    for b in blocks:
        v=[vertices[ii] for ii in b["ids"]]
        ux=[v[1][q]-v[0][q] for q in range(3)]
        vy=[v[3][q]-v[0][q] for q in range(3)]
        wz=[v[4][q]-v[0][q] for q in range(3)]
        det=(ux[1]*vy[2]-ux[2]*vy[1])*wz[0]+(ux[2]*vy[0]-ux[0]*vy[2])*wz[1]+(ux[0]*vy[1]-ux[1]*vy[0])*wz[2]
        if det<=0: raise ValueError(f"Inverted block {b['name']}: det={det}")

    vstr=lambda p: "("+" ".join(f"{a:.12g}" for a in p)+")"
    face_str=lambda face: "("+" ".join(map(str,face))+")"
    parts=[
        "FoamFile\n{\n    version 2.0;\n    format ascii;\n    class dictionary;\n    object blockMeshDict;\n}\n",
        f"// Generated from Yang 2019 Table 4 case {case_id}; straight-pipe idealization\n",
        "scale 1;\n\nvertices\n(\n"]
    parts += ["    "+vstr(p)+"\n" for p in vertices]
    parts.append(");\n\nblocks\n(\n")
    for b in blocks:
        parts.append("    hex "+face_str(b["ids"])+" "+face_str(b["cells"])+" simpleGrading (1 1 1) // "+b["name"]+"\n")
    parts.append(");\n\nedges\n(\n")
    for i,j,point in arcs:
        parts.append(f"    arc {i} {j} {vstr(point)}\n")
    parts.append(");\n\nboundary\n(\n")
    for name,ff in [("inlet",faces_inlet),("outlet",faces_outlet)]:
        parts.append(f"    {name}\n    {{\n        type patch;\n        faces\n        (\n")
        for f in ff: parts.append("            "+face_str(f)+"\n")
        parts.append("        );\n    }\n")
    parts.append(");\n\nmergePatchPairs ();\n\ndefaultPatch\n{\n    name walls;\n    type wall;\n}\n")
    (system/"blockMeshDict").write_text("".join(parts),encoding="utf8")
    control="""FoamFile\n{\n version 2.0;\n format ascii;\n class dictionary;\n object controlDict;\n}\napplication foamRun;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\nendTime 1;\ndeltaT 1;\nwriteControl timeStep;\nwriteInterval 1;\n"""
    (system/"controlDict").write_text(control,encoding="utf8")
    meta={"source":"Yang et al. 2019 Table 4 (experimental, not numerical geometry)","case_id":case_id,
          "D_m":D,"d_m":d,"L_m":L,"restriction_start_m":z_a,"restriction_end_m":z_b,
          "flow_gpm_us":float(row["flow_gpm_us"]),"measured_dp_Pa":float(row["measured_dp_pa"]),
          "unverified":["pressure-tap positions","applicable measured delta-p surfaces","actual pipe fittings","fluid temperature and roughness"],
          "mesh":{"resolution":resolution,"n_vertices":len(vertices),"n_blocks":len(blocks),
                  "n_cells_nominal":sum(math.prod(b["cells"]) for b in blocks),"n_boundary_faces_block_level":len(extfaces),
                  "n_inlet_faces_block_level":len(faces_inlet),"n_outlet_faces_block_level":len(faces_outlet),"n_internal_faces_block_level":sum(n==2 for n in allfaces.values())}}
    (dest/"geometry_metadata.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf8")
    return meta

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--case",default="D1")
    p.add_argument("--resolution",choices=("coarse","medium"),default="coarse")
    p.add_argument("--out",default=None)
    args=p.parse_args()
    print(json.dumps(generate(args.case,args.out,args.resolution),indent=2))
