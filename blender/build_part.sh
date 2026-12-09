#!/bin/sh
# Build one Blender-made part: blender/build_part.sh <script> [variant]
#   blender/build_part.sh m4e1_lower        ->  assets/m4e1_lower.glb (meshopt-compressed)
#   blender/build_part.sh m4e1_upper thr    ->  assets/m4e1_upper_thr.glb
# Needs Blender 4.2 LTS on PATH (headless) and gltfpack (npm i gltfpack; set GLTFPACK=/path/to/gltfpack if not on PATH).
set -e
cd "$(dirname "$0")/.."
P=$1; VAR=$2; N=$P${VAR:+_$VAR}; RAW=/tmp/$N.raw.glb
blender -b --python blender/$P.py -- $RAW $VAR 2>&1 | grep -E "BMG |TRIS|WROTE|Error|Traceback" || true
${GLTFPACK:-gltfpack} -i $RAW -o assets/$N.glb -cc -kn -km -vp 14 -vn 10
ls -l $RAW assets/$N.glb
