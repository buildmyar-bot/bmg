import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
window.THREE = T; window.OrbitControls = OrbitControls; window.RoomEnvironment = RoomEnvironment; window.mergeGeometries = mergeGeometries; window.RoundedBoxGeometry = RoundedBoxGeometry;
