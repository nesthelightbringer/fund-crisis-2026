// Slide 6: IPO price 46.98 TL vs ≈2,320 TL in TLY's portfolio, as two towers in true ratio.
import {
  Scene,
  OrthographicCamera,
  Mesh,
  BoxGeometry,
  MeshStandardMaterial,
  HemisphereLight,
  DirectionalLight,
  Group,
  Vector3,
} from 'three';
import { easeOut } from '../lib/scene3d.js';

const TALL = 7.2;
const SHORT = (TALL * 46.98) / 2320;
const X = 1.7;

export function dstkfScene(host) {
  const scene = new Scene();
  const view = 8.6; // world units visible vertically
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0.1, 100);

  scene.add(new HemisphereLight(0xe4e9f1, 0x14213d, 1.2));
  const key = new DirectionalLight(0xffffff, 2.4);
  key.position.set(-6, 10, 8);
  scene.add(key);

  const geo = new BoxGeometry(1, 1, 1);
  geo.translate(0, 0.5, 0);
  const group = new Group();
  const small = new Mesh(geo, new MeshStandardMaterial({ color: 0xc9d3e3, roughness: 0.6 }));
  small.scale.set(1.3, Math.max(SHORT, 0.04), 1.3);
  small.position.x = -X;
  const tall = new Mesh(geo, new MeshStandardMaterial({ color: 0xf2a65a, roughness: 0.55 }));
  tall.position.x = X;
  tall.scale.set(1.3, 0.001, 1.3);
  group.add(small, tall);
  scene.add(group);

  // HTML labels follow the towers' feet (text stays crisp and selectable).
  const labels = host.querySelectorAll('.t3-label');
  const foot = new Vector3();
  let start = 0;
  let w = 1;
  let h = 1;

  return {
    scene,
    camera,
    resize(nw, nh) {
      w = nw;
      h = nh;
      const aspect = w / h;
      camera.left = (-view * aspect) / 2;
      camera.right = (view * aspect) / 2;
      camera.top = view / 2;
      camera.bottom = -view / 2;
      camera.updateProjectionMatrix();
    },
    enter(now) {
      start = now + 200;
      tall.scale.y = 0.001;
    },
    update(now) {
      const t = (now - start) / 1300; // matches the ≈49× count-up
      tall.scale.y = Math.max(0.001, easeOut(t) * TALL);
      const s = now / 1000;
      group.rotation.y = -0.32 + Math.sin(s * 0.5) * 0.1;
      camera.position.set(0, 8, 14);
      camera.lookAt(0, 3.3, 0);
      group.updateMatrixWorld();
      [small, tall].forEach((m, i) => {
        foot.set(m.position.x, 0, 0).applyMatrix4(group.matrixWorld).project(camera);
        const el = labels[i];
        if (el) el.style.left = `${((foot.x + 1) / 2) * w}px`;
      });
    },
  };
}
