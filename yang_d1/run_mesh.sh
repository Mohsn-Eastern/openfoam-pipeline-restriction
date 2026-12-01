#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v blockMesh >/dev/null || { echo 'OpenFOAM not loaded: source /opt/openfoam13/etc/bashrc (adjust path)' >&2; exit 2; }
blockMesh > log.blockMesh 2>&1
checkMesh -allTopology -allGeometry > log.checkMesh 2>&1
printf '\nMesh check summary:\n'
grep -E 'Mesh OK|Failed|cells:|non-orthogonality|Max skewness' log.checkMesh | tail -15 || true
