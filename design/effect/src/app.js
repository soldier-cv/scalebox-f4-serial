/* Sensor-board interactive page - loads the Blender-exported GLB.
   One board version: no mode switching. */
const L = window.__LAYOUT__;
const { GLTFLoader, OrbitControls } = window;
const app = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
app.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xe8ecf1);
scene.fog = new THREE.Fog(0xe8ecf1, 560, 1200);
const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 1, 2000);
const HOME = new THREE.Vector3(230, 195, 255);
camera.position.copy(HOME);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.dampingFactor = 0.08;
controls.target.set(0, 8, 0); controls.minDistance = 90; controls.maxDistance = 620;
controls.maxPolarAngle = Math.PI * 0.92;

scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa6b4, 1.35));
const key = new THREE.DirectionalLight(0xffffff, 1.5);
key.position.set(180, 240, 160); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -200; key.shadow.camera.right = 200;
key.shadow.camera.top = 200; key.shadow.camera.bottom = -200;
key.shadow.camera.near = 10; key.shadow.camera.far = 700;
key.shadow.bias = -0.0008; scene.add(key);
const fill = new THREE.DirectionalLight(0xcfe0ff, 0.5); fill.position.set(-180, 120, -120); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffe9cf, 0.4); rim.position.set(40, 60, -220); scene.add(rim);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000),
  new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.22 }));
ground.rotation.x = -Math.PI / 2; ground.position.y = -0.5; ground.receiveShadow = true; scene.add(ground);

// glTF from Blender is Y-up. F4's mapping: box (x,y,z) -> three (x, z, -y)
function b2t(x, y, z) { return new THREE.Vector3(x, z, -y); }

const holes = L.openings.map(o => {
  const c = o.color;
  let t = o.name, d = '';
  if (o.id === 'H1') { t = 'H1 M12-5 现场口'; d = 'Ø12.2 · +X Y100 Z22 · 5 芯传感器线（E+/E−/S+/S−/屏蔽）'; }
  if (o.id === 'H2') d = 'Ø16.2 · +X · 带盖（两口同侧）';
  if (o.id === 'H3') d = 'Ø8 · −X Z22 · 红绿双色 5mm 面板插焊 LED';
  if (o.id === 'H4') d = 'Ø8 · −X Z22 · 琥珀 5mm 面板插焊 LED';
  if (o.id === 'H5') d = 'Ø12.2 · +Y · 防凝露';
  return { p: [o.face === '+X' ? 91.1 : o.face === '-X' ? 0 : o.x,
               o.face === '+Y' ? 133.2 : o.y !== undefined ? o.y : 75,
               o.z], c, t, d };
});
holes.push({ p: [64.56, 93.7, 18.3], c: '#ffd86b', t: 'T_SENSOR 传感器 5P 端子', d: '板上 (60,60) · 5 芯一芯一位 · 竖排/螺丝朝上' });
holes.push({ p: [64.56, 63.7, 18.3], c: '#ffd86b', t: 'T_USBC 6P 螺丝端子', d: '板上 (60,30) 同列 · 竖排/螺丝朝上' });
let model = null, lidMesh = null, shellMesh = null;
let autoSpin = false, showLabels = true, showLid = false;
const labelEls = {};

function loadGLB(base64) {
  return new Promise((res, rej) => {
    const bin = atob(base64), bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const loader = new GLTFLoader();
    loader.parse(bytes.buffer, '', gltf => {
      const root = gltf.scene;
      root.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      scene.add(root);
      const box = new THREE.Box3().setFromObject(root), c = box.getCenter(new THREE.Vector3());
      root.position.set(-c.x, -box.min.y, -c.z);
      lidMesh = root.getObjectByName('Lid') || root.getObjectByName('Lid_F3-2') || null;
      shellMesh = root.getObjectByName('Shell_F3-2') || root.getObjectByName('Shell') || null;
      model = root; res(root);
    }, rej);
  });
}

function buildLabels() {
  const wrap = document.getElementById('labels'); wrap.innerHTML = '';
  for (const i in labelEls) { try { delete labelEls[i]; } catch (e) {} }
  holes.forEach((h, i) => {
    const el = document.createElement('div'); el.className = 'lab';
    el.textContent = h.t; el.style.borderColor = h.c;
    wrap.appendChild(el); labelEls[i] = { el, h };
  });
  const list = document.getElementById('holeList'); list.innerHTML = '';
  holes.forEach(h => {
    const d = document.createElement('div'); d.className = 'hole';
    d.innerHTML = `<span class="dot" style="background:${h.c}"></span><div><b>${h.t}</b><br><span>${h.d}</span></div>`;
    list.appendChild(d);
  });
}

const labelTmp = new THREE.Vector3();
function updateLabels() {
  if (!model || !showLabels) return;
  for (const i in labelEls) {
    const { el, h } = labelEls[i];
    const p = b2t(h.p[0], h.p[1], h.p[2]).add(model.position);
    labelTmp.copy(p).project(camera);
    el.style.opacity = labelTmp.z > 1 ? 0 : 1;
    el.style.left = ((labelTmp.x * 0.5 + 0.5) * innerWidth) + 'px';
    el.style.top = ((-labelTmp.y * 0.5 + 0.5) * innerHeight) + 'px';
  }
}

function fillModeBox() {
  const m = L.mode;
  document.getElementById('modeTitle').textContent = '当前版本：' + m.label;
  document.getElementById('modeBody').innerHTML =
    m.desc + '<br><span class="muted">现场线：' +
    m.pinList.join(' / ') + '　|　不贴：MAX3232、SP3485（RS 版另立 PCB）</span>';
}

window.toggleLabels = () => {
  showLabels = !showLabels;
  document.getElementById('btnLbl').classList.toggle('on', showLabels);
  document.getElementById('labels').style.display = showLabels ? 'block' : 'none';
};
window.toggleLid = () => {
  showLid = !showLid; if (lidMesh) lidMesh.visible = showLid;
  document.getElementById('btnLid').classList.toggle('on', showLid);
};
window.toggleShell = () => {
  if (shellMesh) shellMesh.visible = !shellMesh.visible;
  document.getElementById('btnShell').classList.toggle('on', shellMesh ? shellMesh.visible : false);
};
window.toggleSpin = () => {
  autoSpin = !autoSpin;
  document.getElementById('btnSpin').classList.toggle('on', autoSpin);
};
window.resetView = () => { camera.position.copy(HOME); controls.target.set(0, 8, 0); controls.update(); };
window.setView = which => {
  const V = {
    iso: [[230, 195, 255], [0, 8, 0]],
    led: [[-230, 90, 60], [0, 0, 12]],
    field: [[260, 80, 60], [0, 0, 22]],
    top: [[40, 330, 10], [0, 0, 0]],
    wire: [[150, 150, 170], [20, 14, 10]]
  }[which];
  if (!V) return;
  camera.position.set(...V[0]); controls.target.set(...V[1]); controls.update();
};

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight);
});

(async () => {
  await loadGLB(window.__GLB__);
  buildLabels();
  fillModeBox();
  if (lidMesh) lidMesh.visible = showLid;
  document.getElementById('load').style.display = 'none';
  animate();
})();

function animate() {
  requestAnimationFrame(animate);
  if (autoSpin && model) model.rotation.y += 0.004;
  controls.update(); updateLabels(); renderer.render(scene, camera);
}
