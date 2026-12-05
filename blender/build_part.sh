#!/bin/sh
# Build one Blender-made part: blender/build_part.sh m4e1_lower  ->  assets/m4e1_lower.glb (meshopt-compressed)
# Needs Blender 4.2 LTS on PATH (headless) and gltfpack (npm i gltfpack; set GLTFPACK=/path/to/gltfpack if not on PATH).
set -e
cd "$(dirname "$0")/.."
P=$1; RAW=/tmp/$P.raw.glb
blender -b --python blender/$P.py -- $RAW 2>&1 | grep -E "TRIS|WROTE|Error|Traceback" || true
${GLTFPACK:-gltfpack} -i $RAW -o assets/$P.glb -cc -kn -km -vp 14 -vn 10
ls -l $RAW assets/$P.glb
