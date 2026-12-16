// The three.js viewer for the 3D IR wire format (DD-002, ADR-0022, ADR-0023).
//
//   const viewer = new Viewer(canvas);
//   for (const message of messages) viewer.apply(message);   // "mesh" once per key, then "frame"
//   viewer.render();
//
// It draws only from the messages: it knows nothing about physics or Python.
import * as THREE from "three";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";

export const WIRE_VERSION = 1;
const INSTANCE = 23;   // mesh index, position 3, rotation 9 (row-major), scale 3, colour 4, id, layer, outline
const SEGMENT = 11;    // start 3, end 3, colour 4, width
const DEFAULT_BACKGROUND = [236 / 255, 240 / 255, 244 / 255, 1];

// The one place z-up (the world, metres) becomes y-up (three.js): a turn of -90 degrees about x,
// so (x, y, z) becomes (x, z, -y). The root group carries it for everything placed in it; the camera
// and the light, which live outside the root, go through zUp().
const Z_UP = new THREE.Matrix4().makeRotationX(-Math.PI / 2);
export function zUp(x, y, z) {
  return new THREE.Vector3(x, y, z).applyMatrix4(Z_UP);
}

// base64 text to a typed array (little-endian, as every browser and Pyodide are).
export function decode(text, Type = Float32Array) {
  const bytes = Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
  return new Type(bytes.buffer, 0, bytes.byteLength / Type.BYTES_PER_ELEMENT);
}

export class Viewer {
  constructor(canvas, { antialias = true, pixelRatio = Math.min(globalThis.devicePixelRatio || 1, 2),
                        preserveDrawingBuffer = false, creaseAngle = Math.PI / 6 } = {}) {
    this.canvas = canvas;
    this.pixelRatio = pixelRatio;
    this.creaseAngle = creaseAngle;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias, preserveDrawingBuffer });
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    this.scene = new THREE.Scene();
    this.root = new THREE.Group();
    this.root.matrixAutoUpdate = false;
    this.root.matrix.copy(Z_UP);
    this.scene.add(this.root);

    this.camera = new THREE.PerspectiveCamera(45, 1, 0.05, 500);
    this.ambient = new THREE.AmbientLight(0xffffff, 0.35 * Math.PI);
    this.sun = new THREE.DirectionalLight(0xffffff, 0.65 * Math.PI);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.bias = -0.0005;
    this.sun.shadow.normalBias = 0.02;
    this.scene.add(this.ambient, this.sun, this.sun.target);

    this.geometries = new Map();   // mesh key -> BufferGeometry, built once
    this.edges = new Map();        // mesh key -> EdgesGeometry, for outlined instances
    this.slots = [];               // instance slot -> THREE.Mesh, reused frame to frame
    this.lines = new THREE.LineSegments(
      new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ vertexColors: true, transparent: true }));
    this.lines.frustumCulled = false;
    this.root.add(this.lines);
    this.frame = null;             // the last frame message
    this._groundKey = "";
  }

  apply(message) {
    if ((message.v ?? 0) > WIRE_VERSION) {
      throw new Error(`wire version ${message.v} is newer than this viewer (${WIRE_VERSION})`);
    }
    if (message.type === "mesh") this._mesh(message);
    else if (message.type === "frame") this._frame(message);
    // unknown types are ignored, so a newer sender can add kinds of message without breaking this viewer
  }

  _mesh({ key, vertices, triangles }) {
    if (this.geometries.has(key)) return;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(decode(vertices), 3));
    geometry.setIndex(new THREE.BufferAttribute(decode(triangles, Uint32Array), 1));
    // smooth across shallow edges (spheres, capsules), sharp across steep ones (boxes)
    const shaded = toCreasedNormals(geometry, this.creaseAngle);
    shaded.computeBoundingBox();
    shaded.computeBoundingSphere();
    geometry.dispose();
    this.geometries.set(key, shaded);
  }

  _edges(key) {
    if (!this.edges.has(key)) this.edges.set(key, new THREE.EdgesGeometry(this.geometries.get(key), 30));
    return this.edges.get(key);
  }

  _slot(i) {
    if (!this.slots[i]) {
      const mesh = new THREE.Mesh(undefined, new THREE.MeshStandardMaterial({ roughness: 0.75, metalness: 0 }));
      mesh.matrixAutoUpdate = false;
      const outline = new THREE.LineSegments(undefined, new THREE.LineBasicMaterial({ color: 0x1a1a1a }));
      outline.visible = false;
      mesh.add(outline);
      mesh.userData.outline = outline;
      this.root.add(mesh);
      this.slots[i] = mesh;
    }
    return this.slots[i];
  }

  _frame(message) {
    this.frame = message;
    const keys = message.meshes;
    const rows = decode(message.instances);
    const count = rows.length / INSTANCE;
    const ground = new THREE.Box3();
    const all = new THREE.Box3();
    const box = new THREE.Box3();
    for (let i = 0; i < count; i++) {
      const r = rows.subarray(i * INSTANCE, (i + 1) * INSTANCE);
      const key = keys[r[0]];
      const geometry = this.geometries.get(key);
      if (!geometry) throw new Error(`frame ${message.n} uses mesh ${key}, which was never sent`);
      const mesh = this._slot(i);
      mesh.geometry = geometry;
      mesh.visible = true;
      const [px, py, pz] = [r[1], r[2], r[3]];
      const [sx, sy, sz] = [r[13], r[14], r[15]];
      // T * R * S, with R row-major
      mesh.matrix.set(
        r[4] * sx, r[5] * sy, r[6] * sz, px,
        r[7] * sx, r[8] * sy, r[9] * sz, py,
        r[10] * sx, r[11] * sy, r[12] * sz, pz,
        0, 0, 0, 1);
      mesh.matrixWorldNeedsUpdate = true;
      const material = mesh.material;
      material.color.setRGB(r[16], r[17], r[18], THREE.SRGBColorSpace);
      material.opacity = r[19];
      material.transparent = r[19] < 1;
      const layer = r[21];
      material.side = layer === 0 ? THREE.DoubleSide : THREE.FrontSide;
      mesh.userData.id = r[20];
      mesh.castShadow = layer !== 0;
      mesh.receiveShadow = true;
      mesh.renderOrder = layer;
      const outline = mesh.userData.outline;
      outline.visible = r[22] > 0;
      if (outline.visible) outline.geometry = this._edges(key);
      box.copy(geometry.boundingBox).applyMatrix4(mesh.matrix);
      (layer === 0 ? ground : all).union(box);
    }
    for (let i = count; i < this.slots.length; i++) this.slots[i].visible = false;
    this.instanceCount = count;

    this._segments(decode(message.segments));
    // message.shadows are the blob shadows the flat renderer draws; three.js casts real ones instead.

    const bg = message.background ?? DEFAULT_BACKGROUND;
    this.scene.background = new THREE.Color().setRGB(bg[0], bg[1], bg[2], THREE.SRGBColorSpace);

    const c = message.camera;
    this.camera.position.copy(zUp(c[0], c[1], c[2]));
    this.camera.up.copy(zUp(c[6], c[7], c[8]));
    this.camera.lookAt(zUp(c[3], c[4], c[5]));
    this.camera.fov = c[9];

    const l = message.light;
    const ambient = Math.min(Math.max(l[3], 0), 1);
    this.ambient.intensity = ambient * Math.PI;
    this.sun.intensity = (1 - ambient) * Math.PI;
    this._aimLight(zUp(l[0], l[1], l[2]).normalize(), ground.isEmpty() ? all : ground.union(all));
  }

  _segments(rows) {
    const count = rows.length / SEGMENT;
    const positions = new Float32Array(count * 6);
    const colors = new Float32Array(count * 6);
    const color = new THREE.Color();
    for (let i = 0; i < count; i++) {
      const r = rows.subarray(i * SEGMENT, (i + 1) * SEGMENT);
      positions.set(r.subarray(0, 6), i * 6);
      color.setRGB(r[6], r[7], r[8], THREE.SRGBColorSpace);
      colors.set([color.r, color.g, color.b, color.r, color.g, color.b], i * 6);
      // r[10], the width, is ignored: WebGL draws lines one pixel wide
    }
    const g = this.lines.geometry;
    g.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    g.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    this.lines.visible = count > 0;
  }

  // The sun's shadow camera must cover the scene: size it from the ground (or everything), in y-up space.
  _aimLight(direction, bounds) {
    if (bounds.isEmpty()) bounds.set(new THREE.Vector3(-5, -5, 0), new THREE.Vector3(5, 5, 2));
    const boundsUp = bounds.clone().applyMatrix4(Z_UP);
    const sphere = boundsUp.getBoundingSphere(new THREE.Sphere());
    const radius = Math.max(sphere.radius, 1);
    const key = `${sphere.center.toArray().map((v) => v.toFixed(2))} ${radius.toFixed(2)} ${direction.toArray()}`;
    if (key === this._groundKey) return;
    this._groundKey = key;
    this.sun.target.position.copy(sphere.center);
    this.sun.position.copy(sphere.center).addScaledVector(direction, -2 * radius);
    const cam = this.sun.shadow.camera;
    cam.left = cam.bottom = -radius;
    cam.right = cam.top = radius;
    cam.near = 0.01;
    cam.far = 4 * radius;
    cam.updateProjectionMatrix();
    this.sun.target.updateMatrixWorld();
  }

  // Pixel coordinates (CSS pixels, from the canvas's top left) of a world point (z up), or null if behind.
  project(x, y, z) {
    const p = zUp(x, y, z).project(this.camera);
    if (p.z > 1) return null;
    const { width, height } = this.canvas.getBoundingClientRect();
    return [(p.x + 1) / 2 * width, (1 - p.y) / 2 * height];
  }

  render() {
    const { clientWidth: w, clientHeight: h } = this.canvas;
    const size = this.renderer.getSize(new THREE.Vector2());
    if (w > 0 && h > 0 && (size.x !== w || size.y !== h || this.renderer.getPixelRatio() !== this.pixelRatio)) {
      this.renderer.setPixelRatio(this.pixelRatio);
      this.renderer.setSize(w, h, false);
    }
    this.camera.aspect = w > 0 && h > 0 ? w / h : 1;
    this.camera.updateProjectionMatrix();
    this.renderer.render(this.scene, this.camera);
  }
}
