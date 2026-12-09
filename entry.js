import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
window.THREE = T; window.OrbitControls = OrbitControls; window.RoomEnvironment = RoomEnvironment; window.mergeGeometries = mergeGeometries; window.RoundedBoxGeometry = RoundedBoxGeometry;
window.GLTFLoader = GLTFLoader; window.MeshoptDecoder = MeshoptDecoder;   // Blender-made parts (embedded GLB, meshopt-compressed)
