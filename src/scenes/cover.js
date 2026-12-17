// Cover: a city of 2,886 blocks, one per investment fund in Turkey (Sep 2026).
// 131 of them turn red and fall while the "131" counter runs.
import {
  Scene,
  PerspectiveCamera,
  InstancedMesh,
  BoxGeometry,
  MeshStandardMaterial,
  Object3D,
  Color,
  HemisphereLight,
  DirectionalLight,
  Fog,
  Group,
} from 'three';
import { rng, easeOut, easeIn } from '../lib/scene3d.js';

const COLS = 78;
const ROWS = 37; // 78 × 37 = 2,886
const FALLING = 131;
const SPACING = 1;

export function coverScene() {
  const scene = new Scene();
  scene.fog = new Fog(0x14213d, 34, 78);
  const camera = new PerspectiveCamera(30, 16 / 9, 0.1, 200);

  scene.add(new HemisphereLight(0xc9d3e3, 0x0b1428, 1.1));
  const sun = new DirectionalLight(0xffe2c0, 2.2);
  sun.position.set(-18, 30, 14);
  scene.add(sun);

  const geo = new BoxGeometry(1, 1, 1);
  geo.translate(0, 0.5, 0); // base on the ground
  const mat = new MeshStandardMaterial({ roughness: 0.75, metalness: 0.05 });
  const count = COLS * ROWS;
  const mesh = new InstancedMesh(geo, mat, count);
  const group = new Group();
  group.add(mesh);
  scene.add(group);

  const rand = rng(2886);
  const dummy = new Object3D();
  const heights = new Float32Array(count);
  const pos = [];
  const base = new Color();
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const i = r * COLS + c;
      const h = 0.25 + Math.pow(rand(), 2.2) * 2.4;
      heights[i] = h;
      const x = (c - (COLS - 1) / 2) * SPACING;
      const z = (r - (ROWS - 1) / 2) * SPACING;
      pos.push([x, z]);
      dummy.position.set(x, 0, z);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(0.7, h, 0.7);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      base.setHSL(0.62, 0.42, 0.2 + rand() * 0.1);
      mesh.setColorAt(i, base);
    }
  }

  // Pick 131 blocks, biased to the part of the field the camera sees best.
  const chosen = new Set();
  while (chosen.size < FALLING) {
    const r = 6 + Math.floor(rand() * (ROWS - 14));
    const c = 8 + Math.floor(rand() * (COLS - 16));
    chosen.add(r * COLS + c);
  }
  const fallers = [...chosen].map((i) => ({ i, delay: rand() * 0.9, spin: (rand() - 0.5) * 1.4 }));
  const baseColors = fallers.map(({ i }) => {
    const c = new Color();
    mesh.getColorAt(i, c);
    return c;
  });
  const red = new Color(0xd23a30);
  const tmp = new Color();

  let start = 0;
  const DURATION = 1900; // ms, matches the 131 count-up (1.6 s) plus a little

  function place(t) {
    fallers.forEach(({ i, delay, spin }, k) => {
      const local = (t - delay * 0.45) / 0.55; // stagger inside the window
      const [x, z] = pos[i];
      const h = heights[i];
      const fall = easeIn(local);
      dummy.position.set(x, -fall * (h + 7), z);
      dummy.rotation.set(fall * spin, 0, fall * spin * 0.6);
      dummy.scale.set(0.7, h, 0.7);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      tmp.copy(baseColors[k]).lerp(red, easeOut(local * 3));
      mesh.setColorAt(i, tmp);
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor.needsUpdate = true;
  }

  return {
    scene,
    camera,
    resize(w, h) {
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    },
    enter(now) {
      start = now + 250;
      place(0);
    },
    update(now) {
      const t = (now - start) / DURATION;
      if (t <= 1.05) place(Math.max(0, t));
      // Slow drift so the scene feels alive without pulling attention.
      const s = now / 1000;
      group.rotation.y = Math.sin(s * 0.06) * 0.12 - 0.18;
      camera.position.set(Math.sin(s * 0.05) * 2, 21, 37);
      camera.lookAt(0, 0, 3);
    },
  };
}
