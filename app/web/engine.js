// Draws a story pack as a blocky 3D cartoon, one exact frame at a time, and sends every frame to make_video.py.
import * as THREE from 'three';

const $ = (id) => document.getElementById(id);
const job = await (await fetch('/api/job')).json();
const { story, timing, width: W, height: H, fps } = job;
const FONT = '"Nirmala UI","Segoe UI",sans-serif';
const lerp = (a, b, k) => a + (b - a) * k;
const clamp = (v) => Math.min(1, Math.max(0, v));
const ease = (k) => { k = clamp(k); return k * k * (3 - 2 * k); };

// ---------- renderer ----------
const gl = document.createElement('canvas');
const renderer = new THREE.WebGLRenderer({ canvas: gl, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const out = $('out');
out.width = W; out.height = H;
const ctx = out.getContext('2d');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 400);
const sun = new THREE.DirectionalLight(0xffffff, 2.6);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 32, bottom: -32, near: 1, far: 140 });
sun.shadow.bias = -0.0006;
sun.shadow.normalBias = 0.04;
const sky = new THREE.HemisphereLight(0xffffff, 0x8a7a66, 1.7);
scene.add(sun, sun.target, sky);

// ---------- building blocks ----------
const steps = new THREE.DataTexture(new Uint8Array([130, 200, 255]), 3, 1, THREE.RedFormat);
steps.needsUpdate = true;
const STUDIO = story.look === 'studio', RICH = story.look === 'rich' || STUDIO, REAL = RICH || story.look === '3d'; // "rich" = 3d + cloth, brick and wood surfaces, glow, clock tower
// // "look": "3d" = smooth light and no black outlines; without it: comic style
const toon = (color, extra = {}) => REAL ? new THREE.MeshStandardMaterial({ color, roughness: 0.5, metalness: 0, ...extra }) : new THREE.MeshToonMaterial({ color, gradientMap: steps, ...extra });
const ink = new THREE.MeshBasicMaterial({ color: 0x14100e, side: THREE.BackSide, visible: !REAL });
if (REAL) { // soft light from the whole sky, with a bright window that gives plastic a shine
  const room = new THREE.Scene(), M = (c) => new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }), add = (w, h, c, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M(c)); m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m); };
  room.add(new THREE.Mesh(new THREE.SphereGeometry(30, 16, 12), new THREE.MeshBasicMaterial({ color: 0x8fb4d6, side: THREE.BackSide }))); add(40, 40, 0xa08a70, 0, -14, 0); add(16, 10, new THREE.Color(5, 4.8, 4.4), 8, 14, 10); add(6, 14, new THREE.Color(2.5, 2.8, 3.2), -16, 6, 6);
  const g = new THREE.PMREMGenerator(renderer); scene.environment = g.fromScene(room, 0.03).texture; g.dispose();
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 5;
}
// ---------- surfaces for "look": "rich" ----------
const skin3d = {}; // name -> { map, bumpMap }, empty in the other looks, so the same code draws plain colours there
if (RICH) {
  const rnd = (() => { let q = 7; return () => (q = (q * 16807) % 2147483647) / 2147483647; })();
  const make = (name, bump, draw, n = 512) => { const t = canvasTexture(n, n, (c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, n, n); draw(c, n); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; skin3d[name] = { map: t, bumpMap: t, bumpScale: bump, roughness: 0.85 }; };
  const specks = (c, n, k, a, z = 3) => { for (let i = 0; i < k; i++) { c.fillStyle = `rgba(0,0,0,${rnd() * a})`; c.fillRect(rnd() * n, rnd() * n, 1 + rnd() * z, 1 + rnd() * z); } };
  const weave = (c, n, a) => { for (let y = 0; y < n; y += 8) for (let x = 0; x < n; x += 8) { c.fillStyle = `rgba(0,0,0,${(((x + y) / 8) % 2 ? a : 0) + rnd() * 0.05})`; c.fillRect(x, y, 8, 8); } };
  const stitch = (c, n, col) => { c.strokeStyle = 'rgba(0,0,0,.22)'; c.lineWidth = 10; c.strokeRect(24, 24, n - 48, n - 48); c.strokeStyle = col; c.lineWidth = 6; c.setLineDash([26, 16]); c.strokeRect(44, 44, n - 88, n - 88); c.setLineDash([]); };
  make('cloth', 1.2, (c, n) => { weave(c, n, 0.1); stitch(c, n, 'rgba(255,255,255,.75)'); });
  make('denim', 1.4, (c, n) => { for (let i = -n; i < n; i += 9) { c.strokeStyle = `rgba(0,0,0,${0.12 + rnd() * 0.12})`; c.lineWidth = 4; c.beginPath(); c.moveTo(i, 0); c.lineTo(i + n, n); c.stroke(); } stitch(c, n, 'rgba(255,190,90,.9)'); });
  make('hair', 1.5, (c, n) => { for (let i = 0; i < 150; i++) { c.fillStyle = `rgba(0,0,0,${rnd() * 0.16})`; c.fillRect(rnd() * n, 0, 3 + rnd() * 9, n); } });
  make('wood', 1.5, (c, n) => { for (let k = 0; k < 4; k++) { c.fillStyle = `rgba(0,0,0,${0.05 + rnd() * 0.14})`; c.fillRect(k * n / 4, 0, n / 4, n); c.fillStyle = 'rgba(0,0,0,.55)'; c.fillRect(k * n / 4, 0, 6, n); for (let i = 0; i < 14; i++) { c.fillStyle = `rgba(0,0,0,${rnd() * 0.2})`; c.fillRect((k + rnd()) * n / 4, 0, 2, n); } } });
  const bricks = (c, x, y, w, h) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { c.fillStyle = ['#d99a78', '#c98564', '#e0a988', '#bf7a5c'][Math.floor(rnd() * 4)]; c.fillRect(x + i * 64 + (j % 2) * 32 + 2, y + j * 32 + 2, 59, 27); } };
  make('wall', 2, (c, n) => { specks(c, n, 2600, 0.09, 6); c.fillStyle = 'rgba(90,60,40,.5)'; c.fillRect(296, 60, 166, 96); c.fillRect(28, 356, 166, 64); bricks(c, 300, 60, 2, 3); bricks(c, 32, 356, 2, 2); });
  make('brick', 2.5, (c, n) => { c.fillStyle = '#8d7868'; c.fillRect(0, 0, n, n); bricks(c, -32, 0, 9, 16); specks(c, n, 1500, 0.15); });
  make('roof', 3, (c, n) => { for (let y = 0; y < n; y += 64) for (let x = -32; x < n; x += 64) { const q = x + (y / 64 % 2) * 32, g = c.createLinearGradient(0, y, 0, y + 64); g.addColorStop(0, `rgba(0,0,0,${0.5 + rnd() * 0.1})`); g.addColorStop(0.5, `rgba(0,0,0,${rnd() * 0.2})`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.beginPath(); c.roundRect(q + 2, y, 60, 62, [0, 0, 26, 26]); c.fill(); } });
  make('grass', 1, (c, n) => { for (let i = 0; i < 9000; i++) { c.fillStyle = `rgba(${rnd() > 0.5 ? '0,20,0' : '255,255,160'},${rnd() * 0.3})`; c.fillRect(rnd() * n, rnd() * n, 2, 5 + rnd() * 9); } });
}
if (STUDIO) for (const k of ['cloth', 'denim', 'hair']) delete skin3d[k]; // smooth cloth
const tex = (color, name) => toon(color, skin3d[name]);
const repeat = (name, n) => { const q = skin3d[name]; if (!q) return undefined; const t = q.map.clone(); t.repeat.set(n, n); t.needsUpdate = true; return { ...q, map: t, bumpMap: t }; };
function tiled(m, size) { // the pattern keeps its real size on every side of a box
  if (!RICH) return m; const { width: w, height: h, depth: d } = m.geometry.parameters, U = m.geometry.attributes.uv, q = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let i = 0; i < U.count; i++) { const [a, b] = q[Math.floor(i / 4)]; U.setXY(i, U.getX(i) * a / size, U.getY(i) * b / size); } return m;
}
const glowDot = canvasTexture(64, 64, (c) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.25, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.clearRect(0, 0, 64, 64); c.fillStyle = g; c.fillRect(0, 0, 64, 64); });
const windowGlow = new THREE.MeshBasicMaterial({ color: 0xbfe3f2 });
const lamp = [];

function box(w, h, d, mat, x = 0, y = 0, z = 0, line = 0.05) {
  const g = new THREE.BoxGeometry(w, h, d);
  const m = new THREE.Mesh(g, typeof mat === 'object' ? mat : toon(mat));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  if (line) {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w + line * 2, h + line * 2, d + line * 2), ink);
    m.add(o);
  }
  return m;
}
// a box with soft edges, for the characters
function roundGeo(w, h, d, r) {
  const n = 6, g = new THREE.BoxGeometry(w, h, d, n, n, n), P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv;
  const half = [w / 2, h / 2, d / 2]; r = Math.min(r, ...half);
  const bend = (f, H) => { const i = Math.round(f * n), a = r / (2 * H); return i <= 2 ? a * i / 2 : i >= n - 2 ? 1 - a * (n - i) / 2 : lerp(a, 1 - a, (i - 2) / (n - 4)); };
  for (let i = 0; i < P.count; i++) {
    const side = Math.floor(i / ((n + 1) * (n + 1))), q = [P.getX(i), P.getY(i), P.getZ(i)].map((v, j) => (bend(v / (2 * half[j]) + 0.5, half[j]) - 0.5) * 2 * half[j]);
    const c = q.map((v, j) => Math.max(-half[j] + r, Math.min(half[j] - r, v))), m = new THREE.Vector3(q[0] - c[0], q[1] - c[1], q[2] - c[2]).normalize();
    P.setXYZ(i, c[0] + m.x * r, c[1] + m.y * r, c[2] + m.z * r); N.setXYZ(i, m.x, m.y, m.z);
    U.setXY(i, bend(U.getX(i), half[side < 2 ? 2 : 0]), bend(U.getY(i), half[side === 2 || side === 3 ? 2 : 1]));
  }
  return g;
}
function soft(w, h, d, mat, x = 0, y = 0, z = 0, line = 0.045, r = 0.12) {
  if (STUDIO) r = Math.max(r, Math.min(w, h, d) * 0.3);
  const m = new THREE.Mesh(roundGeo(w, h, d, r), typeof mat === 'object' ? mat : toon(mat));
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true;
  if (line) m.add(new THREE.Mesh(roundGeo(w + line * 2, h + line * 2, d + line * 2, r + line), ink));
  return m;
}
function canvasTexture(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
function sign(text, w, h, bg, fg = '#fff') {
  const t = canvasTexture(512, Math.round(512 * h / w), (c, cw, ch) => {
    c.fillStyle = bg; c.fillRect(0, 0, cw, ch);
    c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle';
    let s = ch * 0.62;
    do { c.font = `800 ${s}px ${FONT}`; s -= 2; } while (c.measureText(text).width > cw * 0.9);
    c.fillText(text, cw / 2, ch * 0.54);
  });
  const face = new THREE.MeshBasicMaterial({ map: t });
  const side = toon(0x30261f);
  const m = box(w, h, 0.2, side);
  m.material = [side, side, side, side, face, side];
  return m;
}
function gable(w, h, d, color) {
  const s = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, h)]);
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false });
  g.translate(0, 0, -d / 2);
  const m = new THREE.Mesh(g, toon(color, repeat('roof', 0.33)));
  m.castShadow = m.receiveShadow = true;
  if (!REAL) m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: 0x14100e })));
  return m;
}

// ---------- town ----------
function house(x, z, wall, roof, { w = 8, h = 6, d = 7, name, signColor = '#1d3b6b', turn = 0 } = {}) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = turn;
  g.add(tiled(box(w, h, d, tex(wall, 'wall'), 0, h / 2, 0), 5));
  const r = gable(w + 1.4, 3, d + 1.4, roof);
  r.position.y = h;
  g.add(r);
  g.add(box(1.7, 3.1, 0.2, tex(RICH ? 0x9a6238 : 0x5b3a22, 'wood'), 0, 1.55, d / 2 + 0.05));
  if (RICH) for (const [q, y, a] of [[0, 3.2, 2.1], [0, 0.15, 2.4]]) g.add(box(a, 0.22, 0.5, tex(0x8a5a34, 'wood'), q, y, d / 2 + 0.15, 0));
  for (const wx of [-w * 0.32, w * 0.32]) {
    g.add(box(1.5, 1.6, 0.12, windowGlow, wx, 3, d / 2 + 0.05));
    g.add(box(0.1, 1.6, 0.16, 0xffffff, wx, 3, d / 2 + 0.1, 0));
  }
  if (name) { const s = sign(name, w * 0.8, 1.15, signColor); s.position.set(0, h - 0.9, d / 2 + 0.2); g.add(s); }
  scene.add(g);
  return g;
}
function palm(x, z, s = 1) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.scale.setScalar(s);
  for (let i = 0; i < 7; i++) g.add(box(0.62 - i * 0.03, 1.35, 0.62 - i * 0.03, i % 2 ? 0x8d6b48 : 0x7d5c3c, Math.sin(i * 0.3) * 0.5, 0.65 + i * 1.3, 0));
  for (let i = 0; i < 8; i++) {
    const a = new THREE.Group();
    a.position.set(0.5, 9.5, 0);
    a.rotation.y = (i / 8) * Math.PI * 2;
    const l1 = box(2.2, 0.16, 0.8, 0x3f9a45, 1.1, 0.25, 0);
    l1.rotation.z = 0.2;
    const l2 = box(2.2, 0.16, 0.62, 0x2f8238, 2.9, 0, 0);
    l2.rotation.z = -0.5;
    a.add(l1, l2);
    g.add(a);
  }
  for (const a of [0, 2, 4]) g.add(box(0.5, 0.5, 0.5, 0x6d8f35, 0.5 + Math.cos(a) * 0.5, 9.1, Math.sin(a) * 0.5));
  scene.add(g);
}
function streetLamp(x, z) {
  scene.add(box(0.25, 6, 0.25, 0x333a44, x, 3, z));
  const m = new THREE.MeshBasicMaterial({ color: 0xf4f0dc });
  scene.add(box(0.8, 0.5, 0.8, m, x, 6.2, z));
  lamp.push(m);
}
function phoneTable(x, z) {
  // the old landline: the twist, so it only appears when the story shows it
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.add(box(2.6, 0.2, 1.6, 0x7a4a26, 0, 2.1, 0));
  for (const [a, b] of [[-1.1, -0.6], [1.1, -0.6], [-1.1, 0.6], [1.1, 0.6]]) g.add(box(0.2, 2, 0.2, 0x5b3519, a, 1, b));
  g.add(box(1.5, 0.45, 1, 0xc0281f, 0, 2.45, 0));
  g.add(box(1.0, 0.25, 0.7, 0xa81f18, 0, 2.8, 0));
  g.add(box(1.8, 0.28, 0.36, 0xc0281f, 0, 3.12, 0));
  for (const s of [-0.78, 0.78]) g.add(box(0.36, 0.4, 0.46, 0xc0281f, s, 2.95, 0));
  const dial = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.08, 24), toon(0xf6efe0));
  dial.rotation.x = Math.PI / 2; dial.position.set(0, 2.5, 0.54);
  g.add(dial);
  for (let i = 0; i < 9; i++) {
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.1, 10), new THREE.MeshBasicMaterial({ color: 0x222222 }));
    h.rotation.x = Math.PI / 2; h.position.set(Math.cos(i * 0.62) * 0.2, 2.5 + Math.sin(i * 0.62) * 0.2, 0.56);
    g.add(h);
  }
  for (let i = 0; i < 9; i++) g.add(box(0.12, 0.12, 0.12, 0x222222, 0.9 + (i % 2) * 0.1, 2.3 - i * 0.24, 0.75, 0));
  scene.add(g);
  return g;
}

const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), toon(0x7fb65a, repeat('grass', 50)));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
scene.add(ground);
const road = canvasTexture(256, 256, (c) => {
  c.fillStyle = '#cdbb98'; c.fillRect(0, 0, 256, 256);
  c.strokeStyle = '#a8946f'; c.lineWidth = 5;
  for (let r = 0; r < 4; r++) for (let k = -1; k < 3; k++) c.strokeRect(k * 128 + (r % 2) * 64, r * 64, 128, 64);
});
road.wrapS = road.wrapT = THREE.RepeatWrapping; road.repeat.set(12, 5);
const plaza = new THREE.Mesh(new THREE.PlaneGeometry(76, 26), toon(0xffffff, { map: road }));
plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.03, 2); plaza.receiveShadow = true;
scene.add(plaza);

const S = story.signs || {};
house(-24, -14, 0xf0d9a8, 0xb4472e);
house(-13, -14, 0x9cc7c9, 0x8a3b2a, { name: S.shop1 || 'ചായക്കട', signColor: '#a3261d' });
house(-2, -15, 0xf3b7a0, 0xa9432c, { h: 7 });
house(9, -14, 0xf6e6b4, 0x37618e, { name: S.shop2 || 'മൊബൈൽ കട' });
house(20, -14, 0xc9dba0, 0xb4472e);
house(-34, 4, 0xe8c7d6, 0x8a3b2a, { turn: Math.PI / 2 });
house(-20, 40, 0xd9d3ee, 0x8a3b2a, { turn: Math.PI });
house(-6, 41, 0xf6e6b4, 0xb4472e, { turn: Math.PI });
house(8, 40, 0x9cc7c9, 0x37618e, { turn: Math.PI });
// Grandma's house, right side, with a veranda
const gx = 32, gz = -4;
house(gx, gz - 4, 0xfff3d8, 0xa23a22, { w: 11, h: 6 });
scene.add(box(11, 0.4, 5, 0xa3553a, gx, 0.2, gz + 2));
for (const p of [-5, 5]) scene.add(box(0.5, 5.4, 0.5, 0x6a4124, gx + p, 2.9, gz + 4));
const awning = box(12, 0.3, 5.4, 0xa23a22, gx, 5.7, gz + 2); awning.rotation.x = 0.12; scene.add(awning);
for (const [x, z, s] of [[-29, -8, 1], [-18.5, -10.5, 1.1], [3.5, -10.5, 1], [15, -11, 1.15], [24.5, -10, 0.95], [40, 2, 1.1], [-27, 33, 1], [16, 34, 1.05], [28, 32, 1]]) palm(x, z, s);
for (const [x, z] of [[-16, -7.5], [0, -7.5], [13, -7.5], [22, -7.5]]) streetLamp(x, z);
// bus stop, left side
scene.add(box(6, 0.3, 3, 0x2f6db0, -21, 5.2, -5));
for (const p of [-23.6, -18.4]) scene.add(box(0.25, 5, 0.25, 0x5c6670, p, 2.5, -6));
scene.add(box(5, 0.3, 1.1, 0x9a6a3c, -21, 1.3, -5.8));
const bs = sign(S.bus || 'ബസ് സ്റ്റോപ്പ്', 4.6, 1, '#f2c230', '#1b1b1b'); bs.position.set(-21, 6, -3.6); scene.add(bs);
// football goal, and party lights with speakers: only visible when the story turns them on
function goalPosts(x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z);
  for (const a of [-4.5, 4.5]) g.add(box(0.35, 5.6, 0.35, 0xffffff, a, 2.8, 0));
  g.add(box(9.35, 0.35, 0.35, 0xffffff, 0, 5.6, 0));
  const net = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55 });
  for (let i = -8; i <= 8; i++) g.add(box(0.05, 5.5, 0.05, net, i * 0.55, 2.75, -2, 0));
  for (let i = 0; i <= 9; i++) g.add(box(9, 0.05, 0.05, net, 0, i * 0.6, -2, 0));
  scene.add(g); return g;
}
const bulbs = [];
function partyStage(x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z);
  for (const a of [-6.5, 6.5]) {
    g.add(box(0.3, 8, 0.3, 0x3a2f2a, a, 4, 0), box(1.8, 3, 1.5, 0x23242b, a * 0.86, 1.5, 0.3));
    for (const y of [0.95, 2.2]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.1, 20), toon(0x7d8190)); c.rotation.x = Math.PI / 2; c.position.set(a * 0.86, y, 1.08); g.add(c); }
  }
  for (let i = 0; i <= 12; i++) {
    const m = new THREE.MeshBasicMaterial({ color: 0xffffff }), k = i / 12 * 2 - 1;
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 8), m); b.position.set(k * 6.5, 6.7 + k * k * 1.2, 0); g.add(b); bulbs.push(m);
  }
  scene.add(g); return g;
}
const props = { landline: phoneTable(gx + 1.9, gz + 2.6), goal: goalPosts(18, -4), party: partyStage(-8, -7) };
// a TV, a barber chair and a lift: only visible when the story uses them
function tvSet() {
  const g = new THREE.Group(), c = document.createElement('canvas'); c.width = 512; c.height = 300;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const screen = new THREE.MeshBasicMaterial({ map: tex });
  g.add(box(6.6, 4.1, 0.5, 0x1b1c22, 0, 4.3, 0)); g.add(box(5, 1.9, 1.4, 0x7a4a26, 0, 1.1, 0));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(6.1, 3.6), screen); m.position.set(0, 4.3, 0.33); g.add(m);
  scene.add(g); return { g, c: c.getContext('2d'), tex, screen };
}
function tvDraw(c, show, since, t) {
  const f = (x, y, w, h, col) => { c.fillStyle = col; c.fillRect(x, y, w, h); }, dot = (x, y, q, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, q, 0, 7); c.fill(); };
  c.setTransform(1, 0, 0, 1, 0, 0);
  if (show === 'off') { f(0, 0, 512, 300, '#07080c'); return; }
  if (show === 'film') return; // comes from shootFilm()
  if (show === 'credits') { f(0, 0, 512, 300, '#000'); for (let i = 0; i < 14; i++) { const y = 320 + i * 34 - since * 60; f(150 + (i * 37) % 50, y, 90, 9, '#d8d8d8'); f(270, y, 110 - (i * 29) % 50, 9, '#8f8f8f'); } return; }
  if (show === 'serial') { // a very dramatic close-up that keeps zooming in
    f(0, 0, 512, 300, Math.floor(t * 5) % 7 === 0 ? '#fff2c9' : '#7a1f3d');
    const z = 0.85 + (since % 1.1) * 0.35; c.setTransform(z, 0, 0, z, 256 - 256 * z, 150 - 150 * z);
    f(150, 20, 212, 280, '#1c1210'); f(176, 60, 160, 170, '#c08358'); dot(256, 84, 8, '#c0182f');
    for (const x of [218, 294]) { dot(x, 128, 17, '#fff'); dot(x, 131, 9, '#1d1512'); f(x - 5, 146 + (since * 60) % 46, 9, 20, '#7fd0ff'); }
    c.strokeStyle = '#1d1512'; c.lineWidth = 8; c.beginPath(); c.moveTo(196, 110); c.lineTo(236, 96); c.moveTo(276, 96); c.lineTo(316, 110); c.stroke();
    c.fillStyle = '#7a1020'; c.beginPath(); c.ellipse(256, 196, 22, 16, 0, 0, 7); c.fill(); return;
  }
  f(0, 0, 512, 300, '#2f9e4a'); for (let i = 0; i < 8; i += 2) f(i * 64, 0, 64, 300, '#38ad55');
  f(96, 40, 320, 150, '#e9f4ff'); c.strokeStyle = '#b9c9d8'; c.lineWidth = 2; c.beginPath(); for (let i = 1; i < 16; i++) { c.moveTo(96 + i * 20, 40); c.lineTo(96 + i * 20, 190); } for (let i = 1; i < 8; i++) { c.moveTo(96, 40 + i * 20); c.lineTo(416, 40 + i * 20); } c.stroke();
  c.strokeStyle = '#fff'; c.lineWidth = 12; c.strokeRect(96, 40, 320, 156);
  const goal = show === 'goal', k = goal ? clamp(since / 0.3) : 0, kx = goal ? lerp(256, 190, k) : 256 + Math.sin(t * 5) * 26;
  c.save(); c.translate(kx, 160); c.rotate(goal ? -k * 1.1 : 0); f(-18, -44, 36, 46, '#f2c230'); dot(0, -58, 16, '#a96a42'); f(-46, -46, 28, 12, '#f2c230'); f(18, -46, 28, 12, '#f2c230'); f(-16, 2, 13, 32, '#222'); f(3, 2, 13, 32, '#222'); c.restore();
  const bx = goal ? lerp(256, 372, k) : 256, by = goal ? lerp(256, 84, k) : 256, br = goal ? lerp(24, 14, k) : 24; dot(bx, by, br, '#1a1a1a'); dot(bx, by, br - 3, '#fff'); dot(bx, by, br * 0.35, '#1a1a1a');
  if (goal && k >= 1) { c.font = `900 ${74 + Math.sin(t * 18) * 8}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 20; c.lineJoin = 'round'; c.strokeStyle = '#111'; c.strokeText('ഗോൾ!', 256, 226); c.fillStyle = '#ffd52e'; c.fillText('ഗോൾ!', 256, 226); }
}
function barberChair() {
  const g = new THREE.Group(); g.add(box(2.4, 0.4, 2, 0xb3261e, 0, 1.3, 0.1), box(2.4, 2.4, 0.4, 0xb3261e, 0, 2.7, -0.85), box(0.6, 1.1, 0.6, 0x8d939e, 0, 0.6, 0), box(2, 0.2, 2, 0x5c6670, 0, 0.12, 0));
  for (const a of [-1.35, 1.35]) g.add(box(0.3, 0.3, 1.6, 0x8d939e, a, 1.75, 0.1));
  scene.add(g); return g;
}
function liftRoom(x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z);
  g.add(box(6, 9, 0.3, 0x9aa7b8, 0, 4.5, -3), box(0.3, 9, 5, 0x7f8da0, -3, 4.5, -0.6), box(0.3, 9, 5, 0x7f8da0, 3, 4.5, -0.6), box(6, 0.2, 5, 0x4b4f5a, 0, 0.1, -0.6), box(6, 0.3, 5, 0xc9d2dd, 0, 8, -0.6));
  for (const y of [2.6, 2.95]) g.add(box(5.6, 0.14, 0.2, 0xdfe6ea, 0, y, -2.7));
  g.add(box(14, 26, 0.6, 0xd8b98a, -10, 13, 2), box(14, 26, 0.6, 0xd8b98a, 10, 13, 2), box(6.1, 18, 0.6, 0xd8b98a, 0, 17, 2));
  g.add(box(1.1, 8, 0.25, 0xb9c3cf, -2.5, 4, 1.7), box(1.1, 8, 0.25, 0xb9c3cf, 2.5, 4, 1.7));
  g.add(box(34, 0.12, 16, 0xb9a88c, 0, 0.02, 9.8, 0)); const n = sign('ലിഫ്റ്റ്', 3.4, 1, '#1d3b6b'); n.position.set(0, 8.9, 2.5); g.add(n);
  scene.add(g); return g;
}
function cinemaHall(x, z) { // seats at x -4.2, 0, 4.2 in two rows (z 0 and 5), the screen goes to z -13
  const g = new THREE.Group(), wall = 0x4a1f2b; g.position.set(x, 0, z);
  g.add(box(30, 0.2, 44, 0x3a2a30, 0, 0.02, 2, 0), box(30, 18, 0.4, wall, 0, 9, -16), box(0.4, 18, 38, wall, -13, 9, 2), box(0.4, 18, 38, wall, 13, 9, 2), box(17, 1.6, 3, 0x5a3420, 0, 0.8, -13.6));
  for (const a of [-1, 1]) for (let i = 0; i < 4; i++) g.add(box(0.95, 16, 0.6, 0xa3182c, a * (8 + i * 1.05), 8, -14.6 + (i % 2) * 0.35));
  for (const rz of [0, 5]) for (const rx of [-4.2, 0, 4.2]) { g.add(box(2.7, 0.5, 2, 0xb3202e, rx, 1.25, rz + 0.1), box(2.7, 2.6, 0.4, 0xb3202e, rx, 2.6, rz + 1.15), box(2.4, 1, 1.6, 0x2a2024, rx, 0.5, rz + 0.1)); }
  g.back = box(30, 18, 0.4, wall, 0, 9, 13); g.add(g.back); scene.add(g); return g;
}
const cinema = cinemaHall(-70, 60);
const film = { g: new THREE.Group(), cam: new THREE.PerspectiveCamera(36, 6.1 / 3.6, 0.1, 300), to: new THREE.WebGLRenderTarget(1220, 720, { samples: 4 }), fire: [] }; // the film: whoever stands at [-70, 160]
{ const g = film.g; g.position.set(-70, 0, 160); g.add(box(60, 0.3, 40, 0x2a2430, 0, -0.1, 0, 0));
  for (let i = 0; i < 11; i++) { const h = 7 + (i * 53) % 11, b = box(4.2, h, 4, 0x23202e, -25 + i * 5, h / 2, -13 - (i % 3) * 3, 0); b.rotation.z = ((i * 37) % 7 - 3) * 0.03; for (let k = 0; k < 6; k++) if ((i * 7 + k * 5) % 3) b.add(box(0.7, 0.7, 0.1, new THREE.MeshBasicMaterial({ color: 0xffb347 }), k % 2 ? 1 : -1, h / 2 - 1.5 - Math.floor(k / 2) * 1.9, 2.02, 0)); g.add(b); }
  for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshBasicMaterial({ color: 0xff8a1e, transparent: true })); m.position.set(-14 + i * 7, 2 + (i * 5) % 6, -8); g.add(m); film.fire.push(m); }
  const red = new THREE.PointLight(0xff5a2a, 260, 40, 1.6); red.position.set(-7, 6, -3); const key = new THREE.PointLight(0xcfe0ff, 220, 40, 1.6); key.position.set(6, 9, 9); g.add(red, key); g.visible = false; scene.add(g); film.to.texture.colorSpace = THREE.SRGBColorSpace; }
function shootFilm(since, t) {
  film.fire.forEach((m, i) => { const k = (since * 0.9 + i * 0.37) % 1; m.scale.setScalar(0.4 + k * 3); m.material.opacity = 1 - k; m.material.color.setHSL(0.09 - k * 0.07, 1, 0.6 - k * 0.2); });
  const k = Math.min(1, since / 6); film.cam.position.set(-70 + Math.sin(since * 0.5) * 2, 2.6 + k * 1.4, 160 + 13 - k * 3.5); film.cam.lookAt(-70, 3.9, 160); film.cam.rotation.z = Math.sin(t * 40) * 0.004;
  const bg = scene.background; scene.background = new THREE.Color(0x4a1420); tv.g.visible = false; renderer.setRenderTarget(film.to); renderer.render(scene, film.cam); renderer.setRenderTarget(null); scene.background = bg; tv.g.visible = true;
}
const tv = tvSet(), chair = barberChair(), lift = liftRoom(70, 60), tvLight = new THREE.PointLight(0x9fd0ff, 0, 40, 1.4);
scene.add(tvLight); // on its own, so the screen still lights the faces when hideTv is used
function football() {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.SphereGeometry(0.55, 24, 16), toon(0xffffff)), new THREE.Mesh(new THREE.SphereGeometry(0.61, 24, 16), ink));
  const v = new THREE.IcosahedronGeometry(0.53).attributes.position, seen = new Set();
  for (let i = 0; i < v.count; i++) {
    const n = new THREE.Vector3().fromBufferAttribute(v, i), key = n.toArray().map((q) => q.toFixed(2)).join();
    if (seen.has(key)) continue; seen.add(key);
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.06, 5), new THREE.MeshBasicMaterial({ color: 0x1a1a1a })); d.position.copy(n); d.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n.clone().normalize()); g.add(d);
  }
  g.children[0].castShadow = true; g.visible = false; scene.add(g); return g;
}
function ricePlate() {
  const g = new THREE.Group(); g.position.set(-0.35, 3.1, 1.75);
  const cyl = (a, b, h, c, y) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, 24), toon(c)); m.position.y = y; g.add(m); };
  cyl(1.0, 0.8, 0.16, 0xdfe6ea, 0); cyl(0.35, 0.8, 0.5, 0xf0b63a, 0.3);
  g.add(box(0.5, 0.28, 0.3, 0x9a4a1e, 0.1, 0.62, 0.1, 0.03), box(0.24, 0.24, 0.24, 0xfff6e6, -0.35, 0.48, 0.3, 0.03), box(0.12, 0.05, 0.3, 0x3f9b45, 0.4, 0.5, 0.35, 0));
  return g;
}

// ---------- the night town of "look": "rich": clock tower, sky, lights, fireworks ----------
const DECK = 15; // the balcony of the clock tower: stand at [x, -17] with "up": 15
let town = null;
if (RICH) {
  const g = new THREE.Group(), cx = 0, face = new THREE.Group(); scene.add(g); town = { hands: [], lights: [], shells: [] };
  g.add(tiled(box(8.4, 30, 8, tex(0xe6c7a6, 'brick'), cx, 15, -24), 5), box(13, 0.6, 6.4, tex(0x9a6238, 'wood'), cx, DECK - 0.3, -17.2), box(9.4, 0.7, 9, 0xfff0d6, cx, 27.6, -24));
  for (let i = 0; i <= 8; i++) g.add(box(0.2, 1.3, 0.2, 0xfff0d6, cx - 6.2 + i * 1.55, DECK + 0.65, -14.2, 0)); g.add(box(12.8, 0.24, 0.34, 0xfff0d6, cx, DECK + 1.35, -14.2, 0)); for (const q of [-1, 1]) { g.add(box(0.7, 2.6, 0.7, tex(0x9a6238, 'wood'), cx + q * 5, DECK - 1.8, -19)); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(7.2, 6.5, 4), toon(0xb4472e, repeat('roof', 3))); roof.rotation.y = Math.PI / 4; roof.position.set(cx, 31.2, -24); roof.castShadow = true; g.add(roof);
  const dial = canvasTexture(1024, 1024, (c) => { const a = c.createRadialGradient(512, 512, 60, 512, 512, 512); a.addColorStop(0, '#fff6d8'); a.addColorStop(1, '#f3c877'); c.fillStyle = a; c.fillRect(0, 0, 1024, 1024); c.fillStyle = '#3a2413'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 120px ${FONT}`; for (let i = 1; i <= 12; i++) { const q = i * Math.PI / 6; c.fillText(i, 512 + Math.sin(q) * 380, 520 - Math.cos(q) * 380); } for (let i = 0; i < 60; i++) { c.save(); c.translate(512, 512); c.rotate(i * Math.PI / 30); c.fillRect(-4, -492, i % 5 ? 6 : 14, i % 5 ? 22 : 40); c.restore(); } });
  const disc = new THREE.Mesh(new THREE.CircleGeometry(3.3, 64), new THREE.MeshBasicMaterial({ map: dial, color: 0xe9dcc4 })), rim = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.28, 16, 64), new THREE.MeshStandardMaterial({ color: 0xd8a53a, metalness: 0.7, roughness: 0.3 })); face.position.set(cx, 23.2, -19.8); face.add(disc, rim);
  for (const [w, h, col] of [[0.34, 1.9, 0x23150b], [0.24, 2.7, 0x23150b], [0.1, 2.9, 0xd8232f]]) { const q = new THREE.Group(); q.add(box(w, h, 0.08, new THREE.MeshBasicMaterial({ color: col }), 0, h / 2 - 0.3, 0.1 + town.hands.length * 0.06, 0)); face.add(q); town.hands.push(q); } g.add(face);
  const L = (col, x, y, z, i, d) => { const q = new THREE.PointLight(col, i, d, 1.5); q.position.set(x, y, z); q.full = i; scene.add(q); town.lights.push(q); };
  for (const x of [-16, 0, 13, 22]) L(0xffbd70, x, 6, -6.4, 48, 24); L(0xffe2b8, 0, 21, -9, 34, 24); L(0xffeedd, -5, 9, 15, 95, 34); L(0xffeedd, 14, 9, 14, 75, 32);
  // strings of coloured bulbs over the square and on the balcony
  const cols = [0xff4646, 0xffc52e, 0x4dff7c, 0x46a8ff, 0xff6ae0], at = []; for (const [x0, x1, y, z, sag] of [[-24, -8, 8.6, -6.6, 1.3], [-8, 8, 8.6, -6.6, 1.3], [8, 24, 8.6, -6.6, 1.3], [-24, -4, 10, -9.5, 1.6], [-4, 14, 10, -9.5, 1.6], [-6.3, 6.3, DECK + 1.1, -13.9, 0.5]]) for (let i = 0; i <= 14; i++) { const k = i / 14; at.push([lerp(x0, x1, k), y - sag * 4 * k * (1 - k), z]); }
  town.bulbs = at.map(([x, y, z], i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.17, 10, 8), new THREE.MeshBasicMaterial({ color: cols[i % 5], toneMapped: false })); m.position.set(x, y, z); m.base = new THREE.Color(cols[i % 5]); scene.add(m); return m; });
  // sky, moon, stars and far houses
  const dome = new THREE.Mesh(new THREE.SphereGeometry(230, 32, 20), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, transparent: true, depthWrite: false, toneMapped: false, map: canvasTexture(2048, 1024, (c) => { c.scale(2, 2); const a = c.createLinearGradient(0, 0, 0, 512); a.addColorStop(0, '#070b26'); a.addColorStop(0.3, '#141a4d'); a.addColorStop(0.44, '#3a2a6e'); a.addColorStop(0.5, '#7a3f7c'); a.addColorStop(0.52, '#1a1638'); c.fillStyle = a; c.fillRect(0, 0, 1024, 512); let q = 11; const n = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 700; i++) { c.fillStyle = `rgba(255,255,255,${0.3 + n() * 0.7})`; const z = n() < 0.08 ? 1.3 : 0.6; c.fillRect(n() * 1024, n() * 225, z, z); } }) })); dome.renderOrder = -5; scene.add(dome); town.dome = dome;
  const moon = new THREE.Mesh(new THREE.CircleGeometry(6, 40), new THREE.MeshBasicMaterial({ color: 0xfff4d0, fog: false, toneMapped: false })); moon.position.set(-24, 62, -150); scene.add(moon); town.moon = moon;
  const lit = canvasTexture(128, 256, (c) => { c.fillStyle = '#1a1b3a'; c.fillRect(0, 0, 128, 256); for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { c.fillStyle = (x * 7 + y * 5) % 3 ? '#ffc861' : '#2b2c55'; c.fillRect(12 + x * 30, 14 + y * 30, 16, 18); } }); for (let i = 0; i < 16; i++) { const h = 8 + (i * 47) % 13; const b = new THREE.Mesh(new THREE.BoxGeometry(7, h, 5), new THREE.MeshBasicMaterial({ map: lit, color: 0xb0a4c8 })); b.position.set(-75 + i * 10, h / 2, -46 - (i % 3) * 7); scene.add(b); (town.far ||= []).push(b); }
  // fireworks and confetti: everything follows from the time, so every frame can be drawn on its own
  const N = 9, P = 110, geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * P * 3), 3)); geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * P * 3), 3));
  town.fire = new THREE.Points(geo, new THREE.PointsMaterial({ size: 2.6, map: glowDot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false })); town.fire.frustumCulled = false; scene.add(town.fire);
  town.paper = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.24, 0.36), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), 260); town.paper.frustumCulled = false; for (let i = 0; i < 260; i++) town.paper.setColorAt(i, new THREE.Color(cols[i % 5])); scene.add(town.paper);
  const h = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); }, col = new THREE.Color(), dummy = new THREE.Object3D();
  town.draw = (world, t, n, live, aimAt) => {
    dome.position.copy(camera.position); dome.visible = moon.visible = n > 0.4; dome.material.opacity = n; for (const b of town.far) b.visible = n > 0.4; const on = n > 0.4 && live ? 1 : 0;
    const run = world.clock >= 0, sec = run ? Math.floor(t) * Math.PI / 30 : -Math.PI / 30 + Math.abs(Math.sin(t * 9)) * 0.05 * (Math.floor(t * 1.5) % 2); town.hands[0].rotation.z = -world.clock * Math.PI / 360; town.hands[1].rotation.z = -world.clock * Math.PI / 30; town.hands[2].rotation.z = -sec;
    for (const q of town.lights) q.intensity = q.full * on; town.bulbs.forEach((m, i) => m.material.color.copy(m.base).multiplyScalar(on ? 0.65 + 0.45 * Math.sin(t * 5 + i * 1.9) : 0.35));
    const show = world.fireworks > 0.5; town.fire.visible = town.paper.visible = show; town.flash = 0; if (!show) return;
    const A = geo.attributes.position, C = geo.attributes.color, D = 1.9;
    for (let i = 0; i < N; i++) { const u = world.fireSince + 0.5 - i * 0.21, cyc = Math.floor(u / D), p = (u - cyc * D) / D, x = (h(i, cyc) - 0.5) * 34, y = 27 + h(i + 9, cyc) * 15, z = -38 - h(i + 5, cyc) * 8, hue = h(i + 3, cyc), size = 8 + h(i + 7, cyc) * 5;
      for (let k = 0; k < P; k++) { const j = i * P + k; let b = 0; if (u >= 0 && p < 0.22) { const q = Math.max(0, p / 0.22 - (k % 12) * 0.02); A.setXYZ(j, x, lerp(6, y, q), z); b = k < 12 ? 1 - k / 12 : 0; col.setRGB(1, 0.8, 0.4); }
        else if (u >= 0) { const q = (p - 0.22) / 0.78, a = h(k, i) * 6.283, v = h(k + 40, i) * 2 - 1, w = Math.sqrt(1 - v * v), rad = size * (1 - Math.exp(-4.5 * q)) * (0.75 + 0.25 * h(k, 3)); A.setXYZ(j, x + Math.cos(a) * w * rad, y + v * rad - q * q * 4, z + Math.sin(a) * w * rad); b = (1 - q) ** 1.3 * (q > 0.55 ? 0.5 + 0.5 * Math.sin(t * 60 + k) : 1); col.setHSL((hue + (k % 2) * 0.09) % 1, 1, 0.6); if (!k) town.flash = Math.max(town.flash, Math.exp(-9 * q)); }
        C.setXYZ(j, col.r * b, col.g * b, col.b * b); } }
    A.needsUpdate = C.needsUpdate = true;
    for (let i = 0; i < 260; i++) { const y = 16 - ((world.fireSince * (2.6 + h(i, 1) * 1.6) + h(i, 2) * 16) % 16); dummy.position.set(aimAt[0] + (h(i, 4) - 0.5) * 20 + Math.sin(t * 2 + i) * 0.5, aimAt[1] + y, aimAt[2] + (h(i, 5) - 0.5) * 12); dummy.rotation.set(t * 4 + i, t * 3 + i * 2, 0); dummy.scale.setScalar(dummy.position.distanceTo(camera.position) < 10 ? 0 : 1); dummy.updateMatrix(); town.paper.setMatrixAt(i, dummy.matrix); } town.paper.instanceMatrix.needsUpdate = true;
  };
}

// ---------- Thiruvananthapuram and Christmas (look "rich", only built when the story asks: "sets": true) ----------
const FORT = [130, 0], BUS = [-130, 0], BEACH = [-130, -120], movers = {}; let trip = null;
if (RICH && story.sets) {
  const near = [], area = (at) => { const g = new THREE.Group(); g.position.set(at[0], 0, at[1]); scene.add(g); near.push([g, at]); return g; };
  const flat = (w, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; return m; };
  const tree = (g, x, z, k = 1) => { palm(x, z, k); const q = scene.children.at(-1); q.userData.old = ['palm', x, z, k]; g.add(q); };
  const cyl = (a, b, h, mat, x, y, z, n = 28) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, n), typeof mat === 'object' ? mat : toon(mat)); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; return m; };
  const wheel = (x, z, q = 0.75) => { const m = cyl(q, q, 0.5, 0x1b1b1f, x, q, z); m.rotation.z = Math.PI / 2; m.add(cyl(q * 0.5, q * 0.5, 0.54, 0xc9ced6, 0, 0, 0)); return m; };
  const glass = new THREE.MeshStandardMaterial({ color: 0x9fd4ee, roughness: 0.08, metalness: 0.3 }), light = new THREE.MeshBasicMaterial({ color: 0xfff3b8 });
  const auto = () => { // black and yellow auto-rickshaw, the front looks to +z
    const g = new THREE.Group(), Y = 0xf6b912, B = 0x17181c; g.add(wheel(-1.6, -1.5), wheel(1.6, -1.5), wheel(0, 2.5), soft(3.7, 1.5, 3.6, B, 0, 1.6, -0.9), soft(2.5, 1.7, 1.7, B, 0, 1.75, 1.7, 0, 0.35), soft(3.74, 0.26, 3.64, Y, 0, 2.3, -0.9, 0, 0.06), soft(3.9, 0.5, 5, Y, 0, 6, -0.4, 0, 0.22), soft(3.7, 3.4, 0.3, Y, 0, 4.2, -2.6, 0, 0.1), soft(3, 0.5, 1.5, 0x7a2430, 0, 2.6, -1.6, 0, 0.12), box(2.9, 2.3, 0.1, glass, 0, 4.5, 1.75, 0));
    for (const q of [-1, 1]) { g.add(box(0.16, 3.5, 0.16, Y, q * 1.6, 4.2, 1.7, 0), box(0.16, 3.5, 0.16, Y, q * 1.75, 4.2, -1, 0)); const e = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), light); e.position.set(q * 0.75, 2.1, 2.55); g.add(e); } return g; };
  const bus = (name) => { // side looks to +z
    const g = new THREE.Group(), red = 0xc9242c, cream = 0xf7e6b0; g.add(soft(20, 2.6, 5, red, 0, 2.6, 0, 0, 0.3), soft(20, 3.6, 5, cream, 0, 5.5, 0, 0, 0.35), box(19.6, 0.35, 5.08, 0xf2b51c, 0, 3.85, 0, 0), soft(19.4, 0.35, 4.6, red, 0, 7.4, 0, 0, 0.1));
    for (let i = 0; i < 6; i++) { g.add(box(2.2, 1.9, 0.1, glass, -8 + i * 2.6, 5.6, 2.52, 0), box(2.2, 0.08, 0.14, 0x8d939e, -8 + i * 2.6, 5.3, 2.56, 0)); } g.add(box(2.1, 5.4, 0.14, 0x3a2a26, 8, 4, 2.5, 0), box(0.14, 4, 0.14, 0xe8d9a0, 7.1, 4, 2.7, 0)); for (const x of [-6.5, 5]) for (const z of [-2.2, 2.2]) { const w = cyl(1.15, 1.15, 0.6, 0x1b1b1f, x, 1.15, z); w.rotation.x = Math.PI / 2; w.add(cyl(0.55, 0.55, 0.64, 0xc9ced6, 0, 0, 0)); g.add(w); }
    const n = sign(name, 9, 1.1, '#101418', '#ffd23e'); n.position.set(-2, 7.6, 2.6); g.add(n); return g; };
  const asphalt = (w, d) => toon(0xffffff, { roughness: 0.95, map: canvasTexture(1024, 512, (c) => { c.fillStyle = '#5a5d66'; c.fillRect(0, 0, 1024, 512); for (let i = 0; i < 9000; i++) { c.fillStyle = `rgba(${i % 2 ? '255,255,255' : '0,0,0'},.10)`; c.fillRect((i * 137.5) % 1024, (i * 71.3) % 512, 3, 3); } c.fillStyle = '#f1efe6'; for (let i = 0; i < 9; i++) c.fillRect(i * 120 + 20, 330, 66, 9); }) });
  // 1. East Fort
  { const g = area(FORT); g.add(flat(90, 44, asphalt(), 0, 0.05, 8)); g.children[0].userData.old = ['floor'];
    const sh = new THREE.Shape(); sh.moveTo(-24, 0); sh.lineTo(24, 0); sh.lineTo(24, 10); sh.lineTo(-24, 10); const h = new THREE.Path(); h.moveTo(-3.6, 0); h.lineTo(-3.6, 5); h.absarc(0, 5, 3.6, Math.PI, 0, true); h.lineTo(3.6, 0); sh.holes.push(h);
    const wall = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: false, curveSegments: 24 }), toon(0xf1e3c6, repeat('wall', 0.12))); wall.position.z = -18; wall.castShadow = wall.receiveShadow = true; g.add(wall);
    for (let i = 0; i < 17; i++) if (Math.abs(i - 8) > 2) g.add(box(1.7, 1.3, 3, 0xf1e3c6, -24 + i * 3, 10.6, -16.5, 0)); g.add(soft(13, 5, 3.8, toon(0xf6ead2), 0, 12.4, -16.5, 0, 0.1), box(14, 0.5, 4.4, 0xb4472e, 0, 15, -16.5, 0)); const top = gable(14.6, 3.4, 5, 0xb4472e); top.position.set(0, 15.2, -16.5); g.add(top);
    for (const x of [-9, 9]) g.add(tiled(box(4.4, 13, 4.6, tex(0xeedcb8, 'wall'), x, 6.5, -16.3, 0), 5), box(5, 0.6, 5.2, 0xb4472e, x, 13.2, -16.3, 0)); const n = sign('കിഴക്കേകോട്ട', 11, 2.1, '#1c6b3a'); n.position.set(0, 12.4, -14.4); g.add(n);
    for (const [x, z, a] of [[-13, -9, 60], [14, -8, -70], [20, -3, -95]]) { const q = auto(); q.position.set(x, 0, z); q.rotation.y = a * Math.PI / 180; q.userData.old = ['auto', x, z, a]; g.add(q); } const b = bus('വിഴിഞ്ഞം'); b.position.set(-25, 0, -4); b.userData.old = ['bus', -25, -4, 'വിഴിഞ്ഞം']; g.add(b); tree(g, -17, -13, 1.1); tree(g, 17, -12.5, 1.15); tree(g, 0, -27, 1.2); }
  // 2. Thampanoor bus stand
  { const g = area(BUS); g.add(flat(90, 44, asphalt(), 0, 0.05, 8), tiled(box(60, 12, 4, tex(0xf0d9a8, 'wall'), 0, 6, -17, 0), 5), box(62, 0.8, 9, 0xd9dde2, 0, 12.2, -15, 0)); const n = sign('തമ്പാനൂർ ബസ് സ്റ്റാൻഡ്', 17, 2.2, '#1d3b6b'); n.position.set(0, 10.4, -10.4); g.add(n);
    const a = bus('കോവളം'); a.position.set(-3, 0, -5); g.add(a); const b = bus('ആറ്റിങ്ങൽ'); b.position.set(22, 0, -9); g.add(b); tree(g, -17, -7, 1.1); tree(g, 13, -11.5, 1.2); }
  // 3. Kovalam beach
  { const g = area(BEACH), sand = toon(0xf1d79c, repeat('grass', 14)); g.add(flat(170, 60, sand, 0, 0.05, 14)); const wave = toon(0x1fa3c4, { roughness: 0.12, metalness: 0.1 }), sea = flat(400, 130, wave, 0, 0.08, -78); g.add(sea);
    const foam = [0, 1, 2].map((i) => { const m = flat(170, 1.1, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 }), 0, 0.12 + i * 0.01, -13 - i * 6); g.add(m); return m; }); trip = { foam };
    g.add(new THREE.Mesh(new THREE.DodecahedronGeometry(9, 0), toon(0x6f6a5c)), new THREE.Mesh(new THREE.DodecahedronGeometry(6, 0), toon(0x7d7767))); g.children.at(-2).position.set(13, 0, -36); g.children.at(-1).position.set(21, 0, -32);
    for (let i = 0; i < 6; i++) g.add(cyl(2.1 - i * 0.16, 2.26 - i * 0.16, 3.2, i % 2 ? 0xffffff : 0xd8232f, 12, 8.6 + i * 3.2, -36)); g.add(cyl(2, 2, 0.4, 0x2a2a30, 12, 26.4, -36), cyl(1, 1, 2, new THREE.MeshBasicMaterial({ color: 0xffeeb0 }), 12, 27.6, -36)); const roof = new THREE.Mesh(new THREE.ConeGeometry(1.7, 1.7, 24), toon(0xd8232f)); roof.position.set(12, 29.4, -36); g.add(roof);
    for (const [x, z, c1] of [[-8.5, -6, 0xff5a4d], [10, -7.5, 0x2f8de0], [-17, -9, 0xffc52e]]) { const u = new THREE.Mesh(new THREE.ConeGeometry(3.2, 1.5, 10), toon(c1)); u.position.set(x, 6.4, z); u.castShadow = true; g.add(u, cyl(0.1, 0.1, 6.2, 0xf4efe2, x, 3.1, z), soft(1.9, 0.3, 4.2, 0xffffff, x + 0.6, 0.6, z + 1, 0, 0.1)); }
    const boat = new THREE.Group(); boat.add(soft(9, 1.2, 2, 0x2b6be0, 0, 0.7, 0, 0, 0.5), box(8.4, 0.3, 2.06, 0xffd52e, 0, 1.2, 0, 0)); boat.position.set(-12, 0.1, -26); boat.rotation.y = 0.3; g.add(boat); trip.boat = boat; const n = sign('കോവളം', 5.4, 1.6, '#0f6f8f'); n.position.set(6.6, 5, -8.6); g.add(n, box(0.3, 4.4, 0.3, tex(0x8a5a34, 'wood'), 6.6, 2.2, -8.7, 0)); tree(g, -12, 1, 1.1); tree(g, 15, -2, 1.1); tree(g, -21, -3, 1.2); }
  // Christmas in the town: paper stars, a tree with lights
  { const g = new THREE.Group(); scene.add(g); trip.xmas = g; const cols = [0xffd23e, 0xff4a4a, 0x57e389, 0xff8ad0, 0x6fc3ff], sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, q = i % 2 ? 0.5 : 1.25; sh[i ? 'lineTo' : 'moveTo'](Math.sin(a) * q, Math.cos(a) * q); }
    const star = new THREE.ExtrudeGeometry(sh, { depth: 0.18, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.16, bevelSegments: 1 }); trip.stars = [[-24, 7.4, -9], [-13, 7.8, -9.4], [-7.5, 8.4, -8], [-2, 9, -10.4], [5, 8.2, -8], [9, 7.6, -9.4], [20, 7.6, -9.4], [-4.5, 7.6, -7], [14.5, 8.4, -8]].map(([x, y, z], i) => { const m = new THREE.Mesh(star, new THREE.MeshBasicMaterial({ color: cols[i % 5] })); m.position.set(x, y, z); m.base = new THREE.Color(cols[i % 5]); m.add(box(0.04, 3, 0.04, 0x222222, 0, 2.6, 0, 0)); g.add(m); return m; });
    const T = new THREE.Group(); T.position.set(6.4, 0, -6.6); T.add(cyl(0.5, 0.6, 1.6, tex(0x7a4a26, 'wood'), 0, 0.8, 0)); for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(3.1 - i * 0.65, 3.2, 9), toon(0x1f7a3d, repeat('grass', 4))); m.position.y = 2.7 + i * 1.75; m.rotation.y = i; m.castShadow = true; T.add(m); } trip.balls = []; for (let i = 0; i < 34; i++) { const k = (i % 17) / 17, y = 1.7 + k * 6.4, q = 3.0 * (1 - k * 0.86), a = i * 2.4, m = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), new THREE.MeshBasicMaterial({ color: cols[i % 5] })); m.base = new THREE.Color(cols[i % 5]); m.position.set(Math.sin(a) * q, y, Math.cos(a) * q); T.add(m); trip.balls.push(m); } const top = new THREE.Mesh(star, light); top.scale.setScalar(0.8); top.position.y = 10.6; T.add(top); g.add(T); }
  // things that move: {"prop": "auto", "to": [x, height, z, turn], "dur": 1}
  movers.auto = auto();
  { const g = new THREE.Group(), red = 0xc3182b, gold = new THREE.MeshStandardMaterial({ color: 0xe0ac38, metalness: 0.7, roughness: 0.3 }); g.add(soft(3.6, 1.5, 4.6, red, 0, 1.7, -0.6, 0, 0.35), soft(3.6, 2.6, 0.5, red, 0, 3, -2.8, 0, 0.2), soft(3.7, 0.25, 4.7, gold, 0, 2.45, -0.6, 0, 0.1), soft(3.2, 1.4, 0.5, red, 0, 2.6, 1.7, 0, 0.2)); for (const q of [-1, 1]) { g.add(box(0.22, 0.22, 6, gold, q * 1.5, 0.3, 0, 0), box(0.18, 1, 0.18, gold, q * 1.5, 0.8, 1.2, 0), box(0.18, 1, 0.18, gold, q * 1.5, 0.8, -2, 0));
      const d = new THREE.Group(), fur = toon(0x8f5b34, skin3d.hair), dark2 = 0x4a2c18; d.position.set(q * 1.35, 0, 6.2); d.add(soft(1.3, 1.4, 2.9, fur, 0, 2.6, 0, 0, 0.3), soft(0.8, 1.8, 0.8, fur, 0, 3.9, 1.3, 0, 0.2), soft(1, 1, 1.6, fur, 0, 4.9, 1.8, 0, 0.25), soft(0.3, 0.3, 0.3, 0xf4e6d0, 0, 3, -1.55, 0, 0.1)); const nose = new THREE.Mesh(new THREE.SphereGeometry(0.24, 14, 10), new THREE.MeshBasicMaterial({ color: 0xff2a2a })); nose.position.set(0, 4.95, 2.7); d.add(nose);
      for (const w of [-1, 1]) { d.add(box(0.35, 2, 0.35, fur, w * 0.42, 1, 1, 0), box(0.35, 2, 0.35, fur, w * 0.42, 1, -1, 0), box(0.14, 1.5, 0.14, dark2, w * 0.45, 6, 1.5, 0), box(0.8, 0.14, 0.14, dark2, w * 0.8, 6.2, 1.5, 0), box(0.14, 0.7, 0.14, dark2, w * 1.15, 6.5, 1.5, 0), box(0.13, 0.2, 0.05, 0x111111, w * 0.28, 5.15, 2.62, 0)); } g.add(d, box(0.08, 0.08, 4.6, 0x3a2418, q * 1.35, 2.9, 3.6, 0)); } movers.sleigh = g; }
  { const g = new THREE.Group(); g.add(soft(1.9, 1.5, 1.9, 0x8a2be2, 0, 0.78, 0, 0, 0.08), box(0.34, 1.54, 1.94, 0xffd52e, 0, 0.78, 0, 0), box(1.94, 1.54, 0.34, 0xffd52e, 0, 0.78, 0, 0)); const lid = new THREE.Group(); lid.position.set(0, 1.55, -0.95); lid.add(soft(2.1, 0.4, 2.1, 0x8a2be2, 0, 0.15, 0.95, 0, 0.08), box(0.36, 0.42, 2.12, 0xffd52e, 0, 0.16, 0.95, 0)); for (const q of [-1, 1]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.1, 10, 20), toon(0xffd52e)); b.position.set(q * 0.3, 0.55, 0.95); g.bow = 1; lid.add(b); } g.add(lid); g.lid = lid;
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 0.8, 5, 28, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe27a, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })); beam.position.y = 4; g.beam = beam; const shine = new THREE.PointLight(0xffd76a, 0, 16, 1.4); shine.position.y = 2.6; g.shine = shine; g.add(beam, shine); movers.gift = g; }
  // 4. a home: one room, open to the camera (bed on the left, sofa on the right)
  { const g = area([130, 120]), w = tex(0xf3d9b0, 'wall'), floor = tex(0xb98455, 'wood'); g.add(tiled(box(22, 0.2, STUDIO ? 44 : 18, floor, 0, 0, STUDIO ? 13 : 0, 0), 5), box(22, 12, 0.4, toon(0xf5dfb8), 0, 6, -8, 0), box(0.4, 12, 18, toon(0xeccf9f), -11, 6, 0, 0), box(0.4, 12, 18, toon(0xeccf9f), 11, 6, 0, 0), box(22, 0.7, 0.2, 0xffffff, 0, 0.45, -7.7, 0));
    g.add(box(5, 4.2, 0.2, 0xffffff, -4.5, 7, -7.75, 0), box(4.5, 3.7, 0.1, windowGlow, -4.5, 7, -7.6, 0), box(0.18, 3.7, 0.14, 0xffffff, -4.5, 7, -7.55, 0), soft(0.9, 5, 0.4, 0xd8433b, -7.3, 6.9, -7.4, 0, 0.15), soft(0.9, 5, 0.4, 0xd8433b, -1.7, 6.9, -7.4, 0, 0.15), box(3.4, 7, 0.3, tex(0x9a6238, 'wood'), 7.6, 3.5, -7.7, 0));
    g.add(soft(8.2, 1, 4, tex(0x8a5230, 'wood'), -4.4, 0.7, -4, 0, 0.12), soft(8, 0.7, 3.9, 0xffffff, -4.4, 1.35, -4, 0, 0.25), soft(0.5, 3.6, 4.2, tex(0x8a5230, 'wood'), -8.6, 1.9, -4, 0, 0.15), soft(1.5, 0.5, 2.6, 0xfff4d8, -7.4, 1.9, -4, 0, 0.2)); for (const [x, y, c1] of [[2.3, 7.6, 0x2f8de0], [4.2, 8.2, 0xffc52e]]) g.add(box(1.5, 1.9, 0.12, tex(0x6a4124, 'wood'), x, y, -7.7, 0), box(1.2, 1.6, 0.14, c1, x, y, -7.66, 0));
    trip.lamp = new THREE.PointLight(0xffd9a0, 0, 34, 1.4); trip.lamp.position.set(2, 9.5, 4); g.add(trip.lamp); g.add(cyl(0.5, 0.9, 0.8, new THREE.MeshBasicMaterial({ color: 0xffe7b0 }), 2, 10.6, 0)); }
  // 5. the moon, high above everything: stand at [130, -130] with "up": 60
  { const g = area([130, -130]), grey = toon(0xb9bcc6, repeat('wall', 0.1)); const top = cyl(46, 40, 6, toon(0xb4b7c2, { roughness: 1 }), 0, 57, 0, 60); g.add(top); for (const [x, z, q] of [[-9, -8, 3], [8, -14, 4.5], [14, 2, 2.2], [-15, 4, 2.6], [1, -24, 6]]) { const c1 = new THREE.Mesh(new THREE.TorusGeometry(q, 0.5, 8, 30), grey); c1.rotation.x = Math.PI / 2; c1.position.set(x, 60, z); g.add(c1, flat(q * 1.8, q * 1.8, toon(0x9a9dab), x, 60.04, z)); }
    const earth = new THREE.Mesh(new THREE.SphereGeometry(9, 40, 28), new THREE.MeshBasicMaterial({ fog: false, map: canvasTexture(512, 256, (c) => { c.fillStyle = '#2277d8'; c.fillRect(0, 0, 512, 256); let q = 9; const n = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 60; i++) { c.fillStyle = i < 34 ? '#3fae58' : 'rgba(255,255,255,.75)'; c.beginPath(); c.ellipse(n() * 512, 30 + n() * 196, 12 + n() * 32, 5 + n() * 14, n() * 3, 0, 7); c.fill(); } }) })); earth.position.set(-9, 78, -52); g.add(earth); trip.earth = earth; }
  // more things that move
  for (const [name, c1, c2, c3] of [['slipper', 0x2f8de0, 0xf4f4f4, 0x1b5fae], ['slipper2', 0x8a1f2b, 0xe0b04a, 0xd9a02e]]) { const g = new THREE.Group(), body = new THREE.Group(); body.add(soft(1.5, 0.4, 3.6, c1, 0, 0, 0, 0, 0.18), soft(1.36, 0.14, 3.4, c2, 0, 0.24, 0, 0, 0.06)); for (const q of [-1, 1]) { const b = soft(0.24, 0.3, 1.6, c3, q * 0.42, 0.52, 0.55, 0, 0.1); b.rotation.y = -q * 0.45; b.rotation.x = 0.18; body.add(b); const e = new THREE.Mesh(new THREE.SphereGeometry(0.24, 14, 10), toon(0xffffff)), d = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), toon(0x111111)); e.position.set(q * 0.36, 0.35, 1.75); d.position.set(q * 0.36, 0.36, 1.94); body.add(e, d); const br = box(0.5, 0.12, 0.12, 0x111111, q * 0.38, 0.66, 1.8, 0); br.rotation.z = q * 0.4; body.add(br); }
    const fl = new THREE.Group(); for (const [q, h, c1] of [[0.5, 3, 0xff4a10], [0.32, 2, 0xffc040]]) { const m = new THREE.Mesh(new THREE.ConeGeometry(q, h, 18, 1, true), new THREE.MeshBasicMaterial({ color: c1, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.z = -1.8 - h / 2; fl.add(m); } body.add(fl); g.add(body); g.body = body; g.flame = fl; movers[name] = g; } // slipper2 = Grandma's old one
  { const g = new THREE.Group(), w = toon(0xfbfbf6), y = 0xf2a51c; g.add(soft(2, 1.7, 2.6, w, 0, 2, 0, 0, 0.5), soft(1.2, 1.9, 1.1, w, 0, 3.4, 1, 0, 0.35), soft(0.6, 0.35, 0.7, y, 0, 3.5, 1.8, 0, 0.1), soft(0.35, 0.6, 0.3, 0xd8232f, 0, 3, 1.65, 0, 0.12), soft(1.3, 1.5, 0.6, w, 0, 2.9, -1.5, 0, 0.25)); for (const q of [-1, 1]) { g.add(soft(0.3, 1, 1.7, w, q * 1.08, 2.1, 0, 0, 0.14), box(0.2, 1.2, 0.2, y, q * 0.5, 0.6, 0.2, 0), box(0.55, 0.14, 0.7, y, q * 0.5, 0.08, 0.35, 0), box(0.1, 0.24, 0.24, 0x111111, q * 0.61, 3.75, 1.2, 0)); } const k = new THREE.Group(); k.add(soft(1.4, 0.45, 1.3, 0xf2c230, 0, 4.5, 0.95, 0, 0.12), box(1.2, 0.12, 0.7, 0xf2c230, 0, 4.36, 1.85, 0)); g.add(k); movers.hen = g; }
  for (const [name, c1] of [['cap', story.characters.appu?.cap || '#f2c230'], ['cap2', story.characters.uncle?.cap || '#d8232f']]) { const g = new THREE.Group(); g.add(soft(1.7, 0.5, 1.6, toon(c1), 0, 0.2, 0, 0, 0.12), box(1.3, 0.14, 0.8, toon(c1), 0, 0.02, 1.05, 0)); movers[name] = g; }
  { const g = new THREE.Group(); g.add(soft(8.4, 0.3, 2.6, 0xffffff, 0, 2.7, 0, 0, 0.08), soft(8.2, 1.4, 2.3, 0xf3ead2, 0, 1.95, 0, 0, 0.05)); for (const x of [-2.6, 0, 2.6]) { g.add(soft(2.2, 0.08, 1.7, 0x2f9a45, x, 2.9, 0, 0, 0.04), box(2.1, 0.03, 0.1, 0x8fd36a, x, 2.96, 0, 0)); const rice = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 12), toon(0xffffff)); rice.scale.y = 0.6; rice.position.set(x, 3, 0.25); g.add(rice); [[0xe8a21c, -0.75, -0.4], [0xd8432b, -0.35, -0.55], [0xf4e04a, 0.1, -0.55], [0x8a4a1e, 0.5, -0.5], [0x6fb23a, 0.8, -0.3]].forEach(([c1, dx, dz]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 8), toon(c1)); m.scale.y = 0.6; m.position.set(x + dx, 2.99, dz); g.add(m); }); const pap = cyl(0.36, 0.36, 0.05, 0xf6d06a, x + 0.72, 3.02, 0.35); pap.rotation.x = 0.2; g.add(pap); } movers.sadya = g; }
  { const g = new THREE.Group(); for (const x of [-4.6, 4.6]) g.add(box(0.3, 7, 0.3, tex(0x8a5a34, 'wood'), x, 3.5, 0)); g.add(box(9.2, 0.07, 0.07, 0xf4f4f4, 0, 6.7, 0, 0)); g.cloth = [[-3.2, 1.9, 2.6, 0xe5484d], [-0.9, 2.1, 3.2, 0xffffff], [1.4, 1.8, 2.3, 0x3b82f6], [3.3, 1.5, 3, 0xffc52e]].map(([x, w, h, c1]) => { const p = new THREE.Group(); p.position.set(x, 6.7, 0); p.add(soft(w, h, 0.12, tex(c1, 'cloth'), 0, -h / 2, 0, 0, 0.05), box(0.12, 0.34, 0.2, 0xd8b24a, -w * 0.35, 0, 0, 0), box(0.12, 0.34, 0.2, 0xd8b24a, w * 0.35, 0, 0, 0)); g.add(p); return p; }); movers.line = g; }
  { const drops = new THREE.InstancedMesh(new THREE.BoxGeometry(0.05, 1.5, 0.05), new THREE.MeshBasicMaterial({ color: 0xdff2ff, transparent: true, opacity: 0.6 }), 700); drops.frustumCulled = false; drops.visible = false; scene.add(drops); trip.drops = drops; }
  { const g = new THREE.Group(), disc = (q, col, y) => { const m = new THREE.Mesh(new THREE.CircleGeometry(q, 40), new THREE.MeshBasicMaterial({ color: col })), P = m.geometry.attributes.position; for (let i = 1; i < P.count; i++) { const a = (i - 1) / 40 * 6.2832, w = 1 + 0.07 * Math.sin(a * 5) + 0.05 * Math.sin(a * 9 + 1); P.setXY(i, P.getX(i) * w, P.getY(i) * w); } m.rotation.x = -Math.PI / 2; m.position.y = y; return m; };
    g.add(disc(2.75, 0x3b3d44, 0.07), disc(2.4, 0x15161a, 0.09)); for (let i = 0; i < 19; i++) { const a = i / 19 * 6.283, q = 2.7 + (i * 7 % 4) * 0.12, m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.24 + (i * 5 % 4) * 0.07, 0), toon(i % 3 ? 0x6b6e78 : 0x8a7a66, { roughness: 1 })); m.position.set(Math.cos(a) * q, 0.12, Math.sin(a) * q); m.rotation.set(i, i * 2, 0); m.castShadow = true; g.add(m); } movers.pothole = g; }
  { const g = new THREE.Group(), check = canvasTexture(1024, 128, (c) => { for (let y = 0; y < 2; y++) for (let x = 0; x < 16; x++) { c.fillStyle = (x + y) % 2 ? '#fff' : '#16171b'; c.fillRect(x * 64, y * 64, 64, 64); } }); for (const x of [-5.4, 5.4]) g.add(box(0.4, 9, 0.4, 0xd8232f, x, 4.5, 0)); g.add(box(11.2, 1.1, 0.24, new THREE.MeshBasicMaterial({ map: check }), 0, 7.5, 0)); const n = sign('ഫിനിഷ്', 7, 1.6, '#d8232f', '#fff'); n.position.set(0, 9, 0.02); g.add(n); const l = flat(10.4, 1.3, new THREE.MeshBasicMaterial({ map: check }), 0, 0.08, 0); g.add(l); movers.finish = g; }
  { const g = new THREE.Group(), b = boltMesh(120, 0xffffff, 0x4aa8ff); g.add(b); g.bolt = b; movers.strike = g; }
  { const g = new THREE.Group(), wood = tex(0x8a5230, 'wood'), steel = new THREE.MeshStandardMaterial({ color: 0xe6eaf0, metalness: 0.35, roughness: 0.3 }), dirt = toon(0x9a5a1c), food = toon(0xd98a1e); // the dishes nobody washed: "open": 0 = a dirty tower, 1 = three clean ones
    g.add(soft(3.4, 0.3, 2.4, wood, 0, 2.5, 0, 0, 0.08)); for (const x of [-1.4, 1.4]) for (const z of [-0.9, 0.9]) g.add(box(0.26, 2.4, 0.26, wood, x, 1.2, z, 0)); g.pile = new THREE.Group(); g.clean = new THREE.Group(); g.add(g.pile, g.clean); let y = 2.72;
    const plate = (q, y, on, to) => { const a = cyl(q, q * 0.72, 0.16, steel, 0, y, 0), rim = new THREE.Mesh(new THREE.TorusGeometry(q, 0.05, 8, 36), steel); rim.rotation.x = Math.PI / 2; rim.position.y = 0.08; a.add(rim); if (on) for (let k = 0; k < 4; k++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.16 + 0.06 * (k % 3), 12, 8), k % 2 ? dirt : food), w = k * 1.9 + y * 3; f.scale.y = 0.45; f.position.set(Math.sin(w) * q * 0.82, 0.1, Math.cos(w) * q * 0.82); a.add(f); } to.add(a); return a; };
    for (let i = 0; i < 15; i++) { const pot = i % 5 === 3, q = pot ? 0.78 : 0.98 - (i % 3) * 0.1, a = plate(q, y, true, g.pile); if (pot) { a.add(cyl(q * 0.95, q * 0.8, 0.62, steel, 0, 0.36, 0), cyl(q * 0.8, q * 0.8, 0.04, dirt, 0, 0.68, 0)); y += 0.66; } a.position.x = Math.sin(i * 1.7) * 0.16; a.position.z = Math.cos(i * 2.3) * 0.1; a.rotation.z = Math.sin(i * 2.9) * 0.05; y += 0.23; } for (let i = 0; i < 3; i++) plate(0.95, 2.74 + i * 0.2, false, g.clean); for (const x of [-1.25, 1.28]) g.pile.add(cyl(0.24, 0.2, 0.62, steel, x, 2.95, 0.5)); movers.dishes = g; }
  for (const k in movers) { movers[k].visible = false; scene.add(movers[k]); }
  const day = new THREE.Mesh(new THREE.SphereGeometry(240, 32, 20), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false, map: canvasTexture(2048, 1024, (c) => { const a = c.createLinearGradient(0, 0, 0, 1024); a.addColorStop(0, '#1f7fd6'); a.addColorStop(0.4, '#63bdf0'); a.addColorStop(0.5, '#d5f0fb'); c.fillStyle = a; c.fillRect(0, 0, 2048, 1024); let q = 5; const n = () => (q = (q * 16807) % 2147483647) / 2147483647; c.filter = 'blur(5px)'; for (let i = 0; i < 34; i++) { const x = n() * 2048, y = 300 + n() * 165, z = 0.5 + n(); for (let k = 0; k < 9; k++) { c.fillStyle = `rgba(255,255,255,${0.35 + n() * 0.4})`; c.beginPath(); c.ellipse(x + (n() - 0.5) * 130 * z, y + (n() - 0.7) * 22 * z, 34 * z, 15 * z, 0, 0, 7); c.fill(); } } }) })); day.renderOrder = -6; scene.add(day);
  const dm = new THREE.Object3D(), hh = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  trip.near = near;
  trip.draw = (world, t, n, live, o) => {
    trip.lamp.intensity = live && Math.hypot(camera.position.x - 130, camera.position.z - 120) < 60 ? (n > 0.4 ? 60 : 34) * (world.power > 0.5 ? 1 : 0.12) : 0; trip.earth.rotation.y = t * 0.15;
    const wet = world.rain; trip.drops.visible = wet > 0.05; day.material.color.set(0xffffff).lerp(new THREE.Color(0x6f7c8c), wet); if (wet > 0.05) { sun.intensity *= 1 - 0.7 * wet; sky.intensity *= 1 - 0.25 * wet; trip.drops.count = Math.round(700 * wet); for (let i = 0; i < trip.drops.count; i++) { dm.position.set(o[0] + (hh(i, 1) - 0.5) * 30, 18 - ((t * (24 + hh(i, 3) * 8) + hh(i, 2) * 18) % 18), o[2] + (hh(i, 4) - 0.3) * 24); dm.updateMatrix(); trip.drops.setMatrixAt(i, dm.matrix); } trip.drops.instanceMatrix.needsUpdate = true; }
    day.position.copy(camera.position); day.visible = n < 0.6; for (const [g, at] of near) g.visible = Math.hypot(camera.position.x - at[0], camera.position.z - at[1]) < 75;
    trip.foam.forEach((m, i) => { m.position.z = -12 - i * 7 + Math.sin(t * 1.1 + i * 1.7) * 1.6; m.material.opacity = 0.5 + 0.35 * Math.sin(t * 1.1 + i * 1.7 + 1); }); trip.boat.position.y = 0.1 + Math.sin(t * 1.6) * 0.25; trip.boat.rotation.z = Math.sin(t * 1.3) * 0.05;
    trip.xmas.visible = world.xmas > 0.5; trip.stars.forEach((m, i) => { m.rotation.y = Math.sin(t * 1.3 + i) * 0.35; m.material.color.copy(m.base).multiplyScalar(n > 0.4 ? 1 : 0.8); }); trip.balls.forEach((m, i) => m.material.color.copy(m.base).multiplyScalar(0.6 + 0.5 * Math.sin(t * 6 + i * 1.9)));
    for (const k in movers) { const q = world.props[k], m = movers[k]; m.visible = !!q; if (!q) continue; m.position.set(q.at[0], q.at[1] + (k === 'auto' && q.go ? Math.abs(Math.sin(t * 30)) * 0.08 : 0), q.at[2]); m.rotation.y = q.at[3] * Math.PI / 180; if (k === 'gift') { m.lid.rotation.x = -q.open * 1.9; m.beam.visible = q.open > 0.05; m.beam.material.opacity = 0.13 * q.open; m.shine.intensity = 7 * q.open; } if (k.startsWith('slipper')) { const rest = q.open > 0.5 ? 0 : 1; m.flame.visible = !!rest; m.body.rotation.z = Math.sin(t * 13) * 0.14 * rest; m.body.rotation.x = Math.sin(t * 9) * 0.06 * rest; m.flame.scale.z = 0.8 + 0.25 * Math.sin(t * 50); } if (k === 'strike') { const b = m.bolt, tick = Math.floor(t * 24); b.n = 0; if (q.since < 0.42) for (let i = 0; i < 4; i++) boltLine(b, [zig(i, 5) * 12, 44, -6], [zig(i, 6) * (i ? 9 : 0), i > 1 ? 14 : 0, 0], 22, 1.1, i ? 0.22 : 0.5, tick * 3 + i * 17); boltDone(b); } if (k === 'dishes') { m.pile.visible = q.open < 0.5; m.clean.visible = !m.pile.visible; m.pile.children.forEach((c1, i) => { c1.rotation.x = Math.sin(t * 2.2 + i * 0.35) * 0.02 * Math.min(1, i / 6); }); } if (k === 'hen') m.rotation.z = Math.sin(t * 9) * 0.07; if (k === 'line') m.cloth.forEach((p, i) => { p.visible = i < Math.round(q.open * 4); p.rotation.x = Math.sin(t * 2.4 + i) * 0.12; }); if (k.startsWith('cap')) { m.position.y += Math.sin(t * 4) * 0.12; if (q.go) m.rotation.z = t * 7; else m.rotation.z = 0; } }
  };
}

// ---------- characters ----------
const SHOULDER = 1.43;
const images = {};
async function loadImage(url) {
  if (!url) return null;
  if (!images[url]) images[url] = await new THREE.TextureLoader().loadAsync('/story/' + url).then((t) => { t.colorSpace = THREE.SRGBColorSpace; return t; });
  return images[url];
}
const faceCache = {};
function faceTexture(skin, kind, old, mask) {
  const key = skin + kind + old + (mask || ''), shout = kind.endsWith('!'), open = shout || kind.endsWith('+'); // + means the mouth is open, ! wide open
  if (open) kind = kind.slice(0, -1);
  return faceCache[key] ||= canvasTexture(256, 256, (c) => {
    c.fillStyle = skin; c.fillRect(0, 0, 256, 256);
    if (mask) { // "band #colour" over the eyes, "cowl #colour" for all but the mouth, "full #colour" with glowing eyes
      const [how, col, glow] = mask.split(' '); c.fillStyle = col;
      if (how === 'full') { c.fillRect(0, 0, 256, 256); const g = kind === 'shock' ? 30 : 20; for (const d of [-1, 1]) { c.fillStyle = glow; c.shadowColor = glow; c.shadowBlur = 22; c.beginPath(); c.moveTo(128 + d * 22, 128); c.lineTo(128 + d * 78, 128 - g - 14); c.lineTo(128 + d * 74, 128 + 6); c.closePath(); c.fill(); c.fill(); c.shadowBlur = 0; c.fillStyle = '#fff'; c.beginPath(); c.arc(128 + d * 54, 113, 6, 0, 7); c.fill(); } return; }
      if (how === 'cowl') { c.fillRect(0, 0, 256, 146); c.fillRect(0, 0, 34, 256); c.fillRect(222, 0, 34, 256); c.beginPath(); c.moveTo(100, 145); c.lineTo(128, 164); c.lineTo(156, 145); c.fill(); }
      else { c.beginPath(); c.moveTo(0, 58); c.lineTo(256, 58); c.lineTo(256, 138); c.lineTo(160, 152); c.lineTo(128, 134); c.lineTo(96, 152); c.lineTo(0, 138); c.fill(); }
      c.fillStyle = skin; for (const x of [82, 174]) { c.beginPath(); c.ellipse(x, 113, 33, 28, 0, 0, 7); c.fill(); }
    }
    c.fillStyle = c.strokeStyle = '#1d1512'; c.lineCap = 'round'; c.lineWidth = 9;
    const line = (...p) => { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); };
    const arc = (x, y, r, a, b) => { c.beginPath(); c.arc(x, y, r, a, b); c.stroke(); };
    const eye = (x, r) => { c.beginPath(); c.ellipse(x, 116, r * 0.8, r, 0, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x + 4, 110, r * 0.3, 0, 7); c.fill(); c.fillStyle = '#1d1512'; };
    if (kind === 'blink' || kind === 'sleepy') { line(66, 118, 98, 118); line(158, 118, 190, 118); }
    else if (kind === 'laugh') { arc(82, 124, 17, Math.PI, 0); arc(174, 124, 17, Math.PI, 0); }
    else if (kind === 'frozen') { for (const x of [82, 174]) { line(x - 13, 103, x + 13, 129); line(x + 13, 103, x - 13, 129); } }
    else if (kind === 'proud') { arc(82, 108, 17, 0, Math.PI); arc(174, 108, 17, 0, Math.PI); }
    else if (kind === 'scared') { for (const x of [82, 174]) { c.fillStyle = '#fff'; c.beginPath(); c.arc(x, 114, 27, 0, 7); c.fill(); c.lineWidth = 6; c.stroke(); c.fillStyle = '#1d1512'; c.beginPath(); c.arc(x, 116, 8, 0, 7); c.fill(); } }
    else { const r = kind === 'shock' ? 23 : 17; eye(82, r); eye(174, r); }
    if (kind === 'cry') for (const x of [72, 184]) { c.fillStyle = '#7fd0ff'; c.beginPath(); c.roundRect(x - 9, 134, 18, 74, 9); c.fill(); c.fillStyle = '#1d1512'; }
    if (kind === 'scared') { c.fillStyle = '#7fd0ff'; c.beginPath(); c.arc(226, 74, 11, 0, 7); c.moveTo(215, 71); c.lineTo(226, 46); c.lineTo(237, 71); c.fill(); c.fillStyle = '#1d1512'; }
    c.lineWidth = 8;
    if (kind === 'shock') { line(62, 74, 98, 68); line(158, 68, 194, 74); }
    else if (['sad', 'sleepy', 'cry', 'scared'].includes(kind)) { const q = kind === 'scared' ? -18 : 0; line(62, 90 + q, 98, 78 + q); line(158, 78 + q, 194, 90 + q); }
    else if (kind === 'smug') { line(62, 92, 98, 94); line(158, 74, 194, 62); }
    else if (kind === 'angry') { line(62, 76, 98, 92); line(158, 92, 194, 76); }
    else if (kind !== 'frozen') { line(64, 82, 98, 80); line(158, 80, 192, 82); }
    c.lineWidth = 9;
    if (shout) { c.beginPath(); c.roundRect(82, 144, 92, 86, 26); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.roundRect(92, 149, 72, 17, 6); c.fill(); c.fillStyle = '#d4574e'; c.beginPath(); c.ellipse(128, 212, 30, 14, 0, 0, 7); c.fill(); }
    else if (open) { const big = kind === 'laugh' ? 34 : 27; c.beginPath(); c.arc(128, 166, big, 0, Math.PI); c.closePath(); c.fill(); c.fillStyle = '#d4574e'; c.beginPath(); c.ellipse(128, 166 + big * 0.68, big * 0.5, big * 0.24, 0, 0, 7); c.fill(); }
    else if (kind === 'shock') { c.beginPath(); c.ellipse(128, 188, 17, 23, 0, 0, 7); c.fill(); }
    else if (kind === 'laugh' || kind === 'talk') { c.beginPath(); c.arc(128, 168, kind === 'laugh' ? 34 : 22, 0, Math.PI); c.closePath(); c.fill(); c.fillStyle = '#d4574e'; c.beginPath(); c.ellipse(128, 190, 15, 7, 0, 0, 7); c.fill(); }
    else if (kind === 'scared') { c.beginPath(); c.moveTo(94, 184); for (let i = 1; i < 7; i++) c.lineTo(94 + i * 11, 184 + (i % 2 ? -9 : 9)); c.stroke(); }
    else if (kind === 'smug') { c.beginPath(); c.moveTo(100, 184); c.quadraticCurveTo(140, 196, 166, 166); c.stroke(); }
    else if (kind === 'sad' || kind === 'sleepy' || kind === 'cry') arc(128, 202, 25, Math.PI * 1.2, Math.PI * 1.8);
    else if (kind === 'angry' || kind === 'frozen') line(104, 184, 152, 184);
    else arc(128, 158, 32, Math.PI * 0.2, Math.PI * 0.8);
    if (old) { c.lineWidth = 6; c.strokeStyle = '#2b2b33'; c.strokeRect(50, 90, 64, 54); c.strokeRect(142, 90, 64, 54); line(114, 114, 142, 114); }
  });
}
const eyeCache = {};
function eyesTexture(kind) { // what is left of a face when the lights go out
  const open = kind.endsWith('+') || kind.endsWith('!'), k = open ? kind.slice(0, -1) : kind;
  return eyeCache[kind] ||= canvasTexture(256, 256, (c) => {
    const shut = ['blink', 'laugh', 'proud', 'sleepy'].includes(k), R = ['shock', 'scared'].includes(k) ? 34 : 28;
    for (const [x, d] of [[80, 1], [176, -1]]) {
      if (shut) { c.strokeStyle = '#fff'; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(x - 20, 114); c.lineTo(x + 20, 114); c.stroke(); continue; }
      c.save(); c.beginPath();
      if (k === 'angry') { c.moveTo(x - 50 * d, 74); c.lineTo(x + 50 * d, 112); c.lineTo(x + 50 * d, 170); c.lineTo(x - 50 * d, 170); c.closePath(); c.clip(); c.beginPath(); }
      c.arc(x, 114, R, 0, 7); c.fillStyle = '#fff'; c.fill(); c.fillStyle = '#0a0a12'; c.beginPath(); c.arc(x + (k === 'angry' ? 5 * d : 0), 118, k === 'scared' ? 8 : 12, 0, 7); c.fill(); c.restore();
    }
    if (open) { const h = kind.endsWith('!') ? 62 : 30; c.fillStyle = '#fff'; c.beginPath(); c.roundRect(88, 170, 80, h, 12); c.fill(); c.fillStyle = '#0a0a12'; c.fillRect(96, 184, 64, h - 24 > 8 ? h - 28 : 4); }
  });
}
let dark = 0;
function batteryDraw(c, n) {
  c.clearRect(0, 0, 320, 150);
  const col = n > 50 ? '#35c759' : n > 15 ? '#ffc21a' : '#ff3b30';
  c.lineWidth = 12; c.strokeStyle = '#111'; c.fillStyle = '#fff';
  c.beginPath(); c.roundRect(10, 20, 276, 112, 24); c.fill(); c.stroke();
  c.fillStyle = '#111'; c.fillRect(290, 54, 20, 44);
  c.fillStyle = col; if (n > 0) { c.beginPath(); c.roundRect(22, 32, Math.max(18, 252 * n / 100), 88, 14); c.fill(); }
  c.fillStyle = '#111'; c.font = `900 70px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(Math.round(n) + '%', 148, 80);
}
// a jagged line of light made of thin boxes: n pieces from a to b
const stick = new THREE.Object3D(), zig = (a, b) => { const v = Math.sin(a * 91.7 + b * 47.3) * 43758.5453; return v - Math.floor(v) - 0.5; };
function boltMesh(count, core, glow) {
  const g = new THREE.Group(), geo = new THREE.BoxGeometry(1, 1, 1);
  g.core = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ color: core, toneMapped: false, fog: false }), count);
  g.glow = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ color: glow, toneMapped: false, fog: false, transparent: true, opacity: 0.5, depthWrite: false }), count);
  for (const m of [g.core, g.glow]) { m.frustumCulled = false; g.add(m); } g.n = 0; return g;
}
function boltLine(g, a, b, parts, wild, thick, seed) {
  let from = a; const A = new THREE.Vector3(), B = new THREE.Vector3();
  for (let i = 1; i <= parts; i++) {
    const k = i / parts, off = i === parts ? 0 : wild, to = a.map((v, j) => lerp(v, b[j], k) + zig(seed + j * 7, i) * 2 * off);
    A.set(...from); B.set(...to); const long = A.distanceTo(B), w = thick * (1 - k * 0.75);
    stick.position.copy(A).add(B).multiplyScalar(0.5); stick.up.set(0.1, 1, 0.05); stick.lookAt(B);
    stick.scale.set(w, w, long + w * 0.6); stick.updateMatrix(); g.core.setMatrixAt(g.n, stick.matrix);
    stick.scale.set(w * 3, w * 3, long + w); stick.updateMatrix(); g.glow.setMatrixAt(g.n, stick.matrix); g.n++; from = to;
  }
}
const boltDone = (g) => { for (const m of [g.core, g.glow]) { m.count = g.n; m.instanceMatrix.needsUpdate = true; } g.visible = g.n > 0; };
function boltShape(size, mat) {
  const sh = new THREE.Shape(); [[0.15, 1], [-0.55, -0.12], [-0.08, -0.12], [-0.25, -1], [0.55, 0.22], [0.08, 0.22], [0.42, 1]].forEach(([x, y], i) => sh[i ? 'lineTo' : 'moveTo'](x * size, y * size));
  const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.07, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 1 }), mat); m.castShadow = true; return m;
}
function suit(c, root, body, head, M) { // a hero: "bolt" = colour of the lightning; "hood", "cape", "yoke", "sash" are colours too
  const col = new THREE.Color(c.bolt), shine = new THREE.MeshBasicMaterial({ color: c.bolt, toneMapped: false }), out = {};
  const mark = boltShape(0.62, shine); mark.position.set(0, STUDIO ? 2.96 : 3.12, STUDIO ? 0.55 : 0.52); body.add(mark);
  if (c.yoke && !STUDIO) { const y = M(c.yoke, skin3d.cloth); body.add(soft(2.08, 0.5, 1.08, y, 0, 3.8, 0, 0.03, 0.12), soft(0.34, 1.9, 1.07, y, -0.86, 3, 0, 0, 0.06), soft(0.34, 1.9, 1.07, y, 0.86, 3, 0, 0, 0.06)); }
  if (c.sash && !STUDIO) { const y = M(c.sash); body.add(soft(2.12, 0.26, 1.12, y, 0, 2.1, 0, 0.02, 0.05)); const b = boltShape(0.24, shine); b.position.set(0, 2.1, 0.58); body.add(b); }
  if (c.hood && !STUDIO) { const h = M(c.hood, skin3d.cloth); head.add(soft(1.72, 0.34, 1.6, h, 0, 1.5, -0.04, 0.03, 0.14), soft(1.68, 1.62, 0.28, h, 0, 0.8, -0.74, 0.03, 0.1)); for (const q of [-1, 1]) { head.add(soft(0.24, 1.5, 1.36, h, q * 0.8, 0.78, -0.1, 0.03, 0.1)); if (c.wings) { const w = boltShape(0.42, new THREE.MeshBasicMaterial({ color: c.wings, toneMapped: false })); w.position.set(q * 0.98, 1.15, 0.1); w.rotation.set(-0.5, q * Math.PI / 2, 0); head.add(w); } } }
  if (c.knot && !STUDIO) { const k = M(c.knot, skin3d.cloth); head.add(soft(1.62, 0.46, 1.5, k, 0, 0.83, -0.06, 0.02, 0.08), soft(0.3, 0.3, 0.26, k, 0, 0.84, -0.9, 0.02, 0.08)); out.tails = [-1, 1].map((q) => { const g = new THREE.Group(); g.position.set(q * 0.12, 0.84, -0.98); g.add(soft(0.24, 1.0, 0.07, k, 0, -0.48, 0, 0.02, 0.03)); g.rotation.z = q * 0.3; head.add(g); return g; }); }
  if (c.cape && !STUDIO) { const g = new THREE.Group(), k = M(c.cape, skin3d.cloth); g.position.set(0, 3.95, -0.56); out.flaps = [0, 1, 2].map((i) => { const f = new THREE.Group(); f.position.y = i ? -1.05 : 0; f.add(soft(1.9 + i * 0.22, 1.1, 0.1, k, 0, -0.52, 0, 0.03, 0.04)); return f; }); g.add(out.flaps[0]); out.flaps[0].add(out.flaps[1]); out.flaps[1].add(out.flaps[2]); body.add(g); }
  out.trail = boltMesh(150, 0xffffff, c.bolt); root.add(out.trail);
  out.smoke = Array.from({ length: 16 }, () => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowDot, color: 0xe4e4ea, transparent: true, depthWrite: false })); root.add(m); return m; });
  out.col = col; return out;
}
function heroDraw(ch, s, t) {
  const h = ch.hero, g = h.trail, tick = Math.floor(t * 24), fast = s.moving ? 1 : 0; g.n = 0;
  if (fast && s.trail) for (let i = 0; i < 7; i++) boltLine(g, [zig(i, 1) * 1.5, 0.7 + i * 0.62, -0.5], [zig(i, 2) * 3, 0.6 + i * 0.66, -s.trail * (0.75 + zig(i, tick) * 0.5)], 12, 0.42, 0.13, tick * 3 + i * 11);
  if (s.spark) for (let i = 0; i < 6; i++) { const a = zig(i, tick) * 6.283, y = 0.8 + (zig(i + 9, tick) + 0.5) * 4.6, x = Math.sin(a) * 1.9, z = Math.cos(a) * 1.3; boltLine(g, [x, y, z], [x + zig(i, tick + 3) * 2.6, y + zig(i, tick + 5) * 2.6, z + 0.3], 5, 0.2, 0.07, tick * 5 + i); }
  boltDone(g);
  h.smoke.forEach((m, i) => { const k = (t * 0.8 + i * 0.0625) % 1; m.visible = !!s.smoke; m.position.set(zig(i, 3) * 2.4, 0.2 + k * 2.6, zig(i, 4) * 1.8 + 0.3); m.scale.setScalar(0.5 + k * 1.5); m.material.opacity = 0.75 * (1 - k); });
  const wind = fast ? 1.25 : 0.16, wave = fast ? 26 : 3.2;
  if (h.flaps) h.flaps.forEach((f, i) => { f.rotation.x = wind * (i ? 0.12 : 0.9) + Math.sin(t * wave - i * 1.3) * (fast ? 0.16 : 0.07); });
  if (h.tails) h.tails.forEach((f, i) => { f.rotation.x = 0.35 + wind * 0.9 + Math.sin(t * wave + i) * 0.15; });
}
function handThings(hand) { // {"hold": "ice"}, "melt" or "tea": always upright, whatever the arm does
  const all = {}, ball = (q, col, x, y, z, sy = 1) => { const m = new THREE.Mesh(new THREE.SphereGeometry(q, 22, 16), toon(col, { roughness: 0.35 })); m.scale.y = sy; m.position.set(x, y, z); m.castShadow = true; return m; };
  const cone = () => { const m = new THREE.Mesh(new THREE.ConeGeometry(0.34, 1.05, 20), toon(0xd9963f, repeat('wood', 1))); m.rotation.x = Math.PI; m.castShadow = true; return m; };
  const mk = (name, ...parts) => { const g = new THREE.Group(); g.position.set(0, -0.36, 0.1); g.add(...parts); hand.add(g); all[name] = g; return g; };
  mk('ice', cone(), ball(0.46, 0xff8fb8, 0, 0.75, 0), ball(0.36, 0xfff2d8, 0, 1.25, 0), ball(0.13, 0xd8232f, 0, 1.66, 0));
  const drip = [0, 1, 2].map((i) => ball(0.11, 0xff8fb8, 0, 0, 0, 1.5)); mk('melt', cone(), ball(0.42, 0xff8fb8, 0, 0.53, 0, 0.42), ball(0.2, 0xff8fb8, 0.27, 0.22, 0.2, 2), ball(0.17, 0xff8fb8, -0.28, 0.14, 0.2, 2.3), ball(0.16, 0xfff2d8, 0.02, 0.1, 0.34, 2.2), ball(0.13, 0xd8232f, 0.18, 0.72, 0.1), ...drip).drip = drip;
  const steel = new THREE.MeshStandardMaterial({ color: 0xd4dae0, metalness: 0.75, roughness: 0.25 }), cup = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.26, 0.82, 28), steel), tea = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.04, 28), toon(0xb8742e)), rim = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.035, 10, 28), steel);
  cup.position.y = 0.2; tea.position.y = 0.6; rim.position.y = 0.61; rim.rotation.x = Math.PI / 2; cup.castShadow = true; const steam = Array.from({ length: 6 }, () => new THREE.Sprite(new THREE.SpriteMaterial({ map: glowDot, color: 0xffffff, transparent: true, depthWrite: false }))); mk('tea', cup, tea, rim, ...steam).steam = steam;
  return all;
}
function thingsDraw(ch, s, t) {
  for (const k in ch.things) { const g = ch.things[k]; g.visible = s.hold === k; if (!g.visible) continue; ch.root.updateMatrixWorld(true); const a = new THREE.Quaternion(), b = new THREE.Quaternion(); g.parent.getWorldQuaternion(a); ch.root.getWorldQuaternion(b); g.quaternion.copy(a.invert().multiply(b));
    if (g.steam) g.steam.forEach((m, i) => { const q = (t * 0.55 + i / 6) % 1; m.position.set(Math.sin(t * 2 + i * 2) * 0.12, 0.7 + q * 1.3, 0); m.scale.setScalar(0.22 + q * 0.5); m.material.opacity = 0.55 * Math.sin(q * Math.PI); });
    if (g.drip) g.drip.forEach((m, i) => { const q = (t * 1.3 + i / 3) % 1; m.position.set([-0.24, 0.05, 0.26][i], -0.2 - q * q * 2.4, 0.3); }); }
}
async function makeCharacter(id, c) {
  const root = new THREE.Group(), body = new THREE.Group();
  root.add(body);
  const mats = [];
  const M = (hex, extra) => { const m = toon(hex, extra); mats.push([m, new THREE.Color(hex)]); return m; };
  const skin = c.skin || '#b9784f', shirt = M(c.shirt || '#e2632f', skin3d.cloth), pants = M(c.pants || '#2c3e63', skin3d.denim), sk = M(skin);
  const torso = soft(2, 2, 1, shirt, 0, 3, 0);
  if (c.shirtImage) torso.material = [shirt, shirt, shirt, shirt, M('#ffffff', { map: await loadImage(c.shirtImage) }), shirt];
  if (c.shirtText) torso.material = [shirt, shirt, shirt, shirt, M('#ffffff', { map: canvasTexture(512, 512, (g) => { g.fillStyle = c.shirt; g.fillRect(0, 0, 512, 512); g.font = `900 190px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 34; g.strokeStyle = '#1b1b1b'; g.strokeText(c.shirtText, 256, c.beard ? 300 : 250); g.fillStyle = '#ffd52e'; g.fillText(c.shirtText, 256, c.beard ? 300 : 250); }) }), shirt];
  body.add(torso);
  if (c.stripe) { const s = M(c.stripe); const b = box(0.34, 2.02, 1.04, s, -0.45, 3, 0, 0); b.rotation.z = 0.32; b.scale.y = 0.94; body.add(b, box(2.03, 0.18, 1.04, s, 0, 0.2, 0, 0)); }
  // arms: a sleeve, an elbow, a forearm and a hand with fingers (side: -1 left, 1 right)
  const glove = c.gloves ? M(c.gloves, skin3d.cloth) : sk;
  const arm = (side) => {
    const g = new THREE.Group(), fore = new THREE.Group(), hand = new THREE.Group(); g.position.set(side * SHOULDER, 3.6, 0);
    g.add(soft(0.8, 1.2, 0.84, shirt, 0, -0.22, 0), soft(0.86, 0.16, 0.9, shirt, 0, -0.76, 0, 0.03, 0.06));
    fore.position.y = -0.78; fore.add(soft(0.66, 0.9, 0.7, glove, 0, -0.3, 0));
    hand.position.y = -0.76; hand.add(soft(0.68, 0.36, 0.6, glove, 0, -0.06, 0));
    for (let i = 0; i < 4; i++) hand.add(soft(0.66, 0.34, 0.15, glove, 0, -0.32 + (i === 0 || i === 3 ? 0.04 : 0), -0.23 + i * 0.153, 0.022, 0.06));
    const thumb = soft(0.2, 0.36, 0.2, glove, -side * 0.3, -0.12, 0.34, 0.025, 0.07); thumb.rotation.x = -0.45; hand.add(thumb);
    fore.add(hand); g.add(fore); body.add(g); g.userData = { fore, hand, side }; return g;
  };
  const shoe = c.shoes ? M(c.shoes) : pants;
  const legOf = (x) => { const g = new THREE.Group(); g.position.set(x, 2, 0); g.add(soft(0.95, 1.5, 0.95, pants, 0, -0.7, 0), soft(0.94, 0.5, 1.12, shoe, 0, -1.68, 0.09)); if (c.shoes) g.add(soft(0.98, 0.14, 1.18, 0x8b857c, 0, -1.92, 0.09, 0.03, 0.05)); body.add(g); return g; };
  const armL = arm(-1), armR = arm(1), legL = legOf(-0.5), legR = legOf(0.5);
  if (!c.stripe && !(STUDIO && c.bolt)) body.add(soft(2.04, 0.2, 1.04, 0x2a2320, 0, 2.08, 0, 0.02, 0.05), soft(0.34, 0.24, 0.08, 0xd8b24a, 0, 2.08, 0.54, 0.02, 0.04)); // belt
  if (!c.shirtImage && !c.stripe && !(STUDIO && c.bolt)) for (const q of [-1, 1]) { const k = soft(0.56, 0.2, 0.1, shirt, q * 0.27, 3.86, 0.53, 0.025, 0.04); k.rotation.z = q * 0.42; body.add(k); } // collar
  const head = new THREE.Group(); head.position.y = 4; body.add(head);
  const face = M('#ffffff');
  const hb = soft(1.5, 1.4, 1.4, sk, 0, 0.72, 0, 0.045, 0.14);
  hb.material = [sk, sk, sk, sk, face, sk];
  head.add(hb); for (const q of [-1, 1]) head.add(soft(0.16, 0.36, 0.3, sk, q * 0.79, 0.68, 0.02, 0.03, 0.07)); // ears
  const hair = M(c.hair || '#1c1512', skin3d.hair);
  const custom = await loadImage(c.faceImage);
  const hat = new THREE.Group(), half = new THREE.Group(), eyes = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.4), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false }));
  eyes.position.set(0, 0.72, 0.76); half.add(box(0.84, 0.5, 1.56, hair, -0.42, 1.55, -0.02), box(0.84, 1.1, 0.34, hair, -0.42, 1.0, -0.72)); for (let i = 0; i < 3; i++) half.add(box(0.3, 0.4, 0.5, hair, -0.72 + i * 0.3, 1.9, 0.1));
  const tape = box(1.0, 0.34, 0.06, 0xe9e4d4, 0, 0.42, 0.75, 0.02); tape.rotation.z = 0.06;
  head.add(hat, half, eyes, tape);
  if (c.hairStyle !== 'none') {
    hat.add(box(1.66, 0.42, 1.56, hair, 0, 1.52, -0.02), box(1.66, 1.1, 0.34, hair, 0, 1.0, -0.72));
    if (c.hairStyle === 'bun') hat.add(box(0.8, 0.7, 0.6, hair, 0, 1.2, -1.1));
    else if (c.hairStyle === 'long') { hat.add(box(1.7, 1.9, 0.36, hair, 0, 0.35, -0.76)); for (const s of [-0.82, 0.82]) hat.add(box(0.2, 1.3, 0.9, hair, s, 0.8, -0.25)); }
    else if (c.hairStyle === 'spiky') for (let i = 0; i < 4; i++) { const p = box(0.42, 0.6, 0.6, hair, -0.6 + i * 0.4, 1.85, 0.2 - (i % 2) * 0.35); p.rotation.z = 0.3 - i * 0.2; hat.add(p); }
    else hat.add(box(1.1, 0.26, 0.24, hair, -0.2, 1.36, 0.74));
  }
  if (c.cap) { hat.add(box(1.7, 0.5, 1.6, M(c.cap), 0, 1.62, 0), box(1.3, 0.14, 0.8, M(c.cap), 0, 1.44, 1.05)); }
  if (c.beard) { const b = M(c.beard, skin3d.hair); head.add(soft(1.5, 0.5, 0.42, b, 0, -0.02, 0.66), soft(0.9, 0.36, 0.36, b, 0, -0.32, 0.7)); for (const q of [-1, 1]) { const k = soft(0.5, 0.17, 0.16, b, q * 0.27, 0.56, 0.78, 0.02, 0.06); k.rotation.z = -q * 0.22; head.add(k, soft(0.2, 0.7, 0.5, b, q * 0.76, 0.3, 0.42)); } }
  const plain = new Set(head.children);
  if (c.partyHat) { const k = new THREE.Mesh(new THREE.ConeGeometry(0.6, 1.3, 24), toon(c.partyHat)), pom = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), toon(0xffffff)); k.position.set(0, 2.3, 0); pom.position.set(0, 3, 0); k.castShadow = true; head.add(k, pom); for (let i = 0; i < 3; i++) { const o = new THREE.Mesh(new THREE.TorusGeometry(0.52 - i * 0.17, 0.05, 8, 24), toon(0xffd52e)); o.rotation.x = Math.PI / 2; o.position.set(0, 1.8 + i * 0.36, 0); head.add(o); } }
  if (c.suitcase) { const k = new THREE.Group(), w = tex(0x8a5230, 'wood'); k.position.set(2.7, 0, 0.5); k.add(soft(1.9, 1.4, 0.7, w, 0, 0.75, 0), box(0.16, 1.44, 0.76, 0xd8b24a, -0.55, 0.75, 0, 0), box(0.16, 1.44, 0.76, 0xd8b24a, 0.55, 0.75, 0, 0), box(0.6, 0.14, 0.14, 0x2a2320, 0, 1.6, 0, 0)); root.add(k); }
  if (c.moustache && !STUDIO) for (const q of [-1, 1]) { const k = soft(0.52, 0.2, 0.16, M(c.moustache), q * 0.25, 0.5, 0.78, 0.02, 0.07); k.rotation.z = -q * 0.16; if (c.moustacheSize) { k.scale.setScalar(c.moustacheSize); k.position.x *= c.moustacheSize; } head.add(k); }
  if (c.shades) { const k = toon(0x0c0d12, { roughness: 0.1 }); head.add(box(0.62, 0.42, 0.08, k, -0.38, 0.84, 0.77, 0), box(0.62, 0.42, 0.08, k, 0.38, 0.84, 0.77, 0), box(1.56, 0.1, 0.08, k, 0, 0.99, 0.76, 0)); }
  if (c.santaHat) { const w = toon(0xfafafa, skin3d.hair), red = toon(0xd01f2e, skin3d.cloth); const a = new THREE.Mesh(new THREE.ConeGeometry(0.86, 1.3, 24), red), b = new THREE.Mesh(new THREE.ConeGeometry(0.36, 1.1, 20), red), pom = new THREE.Mesh(new THREE.SphereGeometry(0.26, 16, 12), w); a.position.set(0, 2.2, 0); b.position.set(0.5, 2.62, 0); b.rotation.z = -1.75; pom.position.set(1.1, 2.4, 0); a.castShadow = b.castShadow = true; head.add(soft(1.86, 0.44, 1.76, w, 0, 1.52, 0, 0, 0.18), a, b, pom); }
  if (c.trim) { const w = toon(0xfafafa, skin3d.hair); body.add(soft(0.34, 1.7, 0.1, w, 0, 3.05, 0.53, 0, 0.04), soft(2.14, 0.3, 1.14, w, 0, 1.8, 0, 0, 0.1)); for (const g of [armL, armR]) g.add(soft(0.92, 0.26, 0.96, w, 0, -0.74, 0, 0, 0.1)); }
  if (c.sack) { const w = toon(0x9a6a3c, skin3d.cloth); body.add(soft(2.3, 2.5, 1.5, w, 0, 3.3, -1.32, 0, 0.6), soft(0.8, 0.6, 0.7, w, 0, 4.7, -1.2, 0, 0.2)); }
  if (c.mundu && !STUDIO) { const w = toon(0xfbf7ea, skin3d.cloth); body.add(soft(2.12, 1.75, 1.36, w, 0, 1.3, 0.03, 0, 0.12), box(2.14, 0.16, 1.38, 0xd8a53a, 0, 0.56, 0.03, 0), box(0.16, 1.7, 1.38, 0xd8a53a, 0.6, 1.3, 0.03, 0)); }
  if (c.towel) body.add(soft(0.5, 0.14, 1.3, M(c.towel), 0.72, 4.06, 0, 0, 0.05), soft(0.5, 1.5, 0.12, M(c.towel), 0.72, 3.4, 0.58, 0, 0.05));
  if (c.snack) { const f = toon(0xe59a2c, { roughness: 0.7 }); const k = soft(0.36, 1.3, 0.36, f, 0, -0.42, 0.42, 0, 0.16); k.rotation.x = 1.2; armR.userData.hand.add(k); }
  const rocket = new THREE.Group(); let flame = null; // a giant firework on the back
  if (RICH) {
    const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.72, 5.4, 28), toon(0xffffff, { map: canvasTexture(256, 256, (g) => { g.fillStyle = '#d8232f'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#ffd52e'; for (let i = -2; i < 5; i++) { g.beginPath(); g.moveTo(0, i * 80); g.lineTo(256, i * 80 + 160); g.lineTo(256, i * 80 + 196); g.lineTo(0, i * 80 + 36); g.fill(); } }) }));
    const nose = new THREE.Mesh(new THREE.ConeGeometry(1.0, 1.6, 28), toon(0x2b6be0)); tube.position.y = 3.7; nose.position.y = 7.2; tube.castShadow = nose.castShadow = true; rocket.add(tube, nose, box(0.16, 4.5, 0.16, 0xc9a06a, 0.75, 1.4, 0, 0));
    flame = new THREE.Group(); flame.position.y = 1.0; const F = (q, h, col) => { const m = new THREE.Mesh(new THREE.ConeGeometry(q, h, 20, 1, true), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, side: THREE.DoubleSide })); m.rotation.x = Math.PI; m.position.y = -h / 2; flame.add(m); }; F(0.75, 4.6, 0xff4a10); F(0.5, 3.2, 0xffa020); F(0.28, 1.9, 0xfff2b0);
    for (let i = 0; i < 26; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowDot, color: i % 3 ? 0xffb545 : 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); flame.add(m); }
    const fire = new THREE.PointLight(0xffa040, 90, 22, 1.5); fire.position.y = -1; flame.add(fire); rocket.add(flame); rocket.position.z = -1.35; body.add(rocket, box(2.14, 0.2, 1.14, 0x4a3020, 0, 3.3, 0, 0)); rocket.strap = body.children.at(-1);
  }
  let jaw = null;
  if (c.villain) { // our own "Doctor Doom": a village doctor with a steel mask, a green cloak and a stethoscope
    const steel = REAL ? new THREE.MeshStandardMaterial({ color: 0xa9b2ba, roughness: 0.28, metalness: 0.75 }) : toon(0xa9b2ba), hole = new THREE.MeshBasicMaterial({ color: 0x0b0d10 }), glow = new THREE.MeshBasicMaterial({ color: 0x9dff6a }), cloth = M(c.cloak || '#1f7a45');
    head.add(soft(1.56, 0.92, 0.2, steel, 0, 1.0, 0.74, 0.03, 0.08)); jaw = new THREE.Group(); jaw.add(soft(1.42, 0.52, 0.22, steel, 0, 0.28, 0.74, 0.03, 0.08)); for (let i = 0; i < 5; i++) jaw.add(box(0.09, 0.3, 0.05, hole, -0.4 + i * 0.2, 0.28, 0.85, 0)); head.add(jaw);
    for (const q of [-1, 1]) { const e = box(0.4, 0.15, 0.05, hole, q * 0.36, 0.98, 0.84, 0), g2 = box(0.15, 0.08, 0.05, glow, q * 0.33, 0.97, 0.865, 0); e.rotation.z = g2.rotation.z = q * 0.22; head.add(e, g2); for (const y of [0.7, 1.32]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), steel); b.position.set(q * 0.66, y, 0.85); head.add(b); } }
    head.add(soft(1.9, 0.34, 1.9, cloth, 0, 1.68, -0.02), soft(1.9, 1.9, 0.3, cloth, 0, 0.85, -0.85), soft(0.28, 1.75, 1.6, cloth, -0.92, 0.82, -0.08), soft(0.28, 1.75, 1.6, cloth, 0.92, 0.82, -0.08));
    const cape = soft(3.1, 3.7, 0.16, cloth, 0, 2.05, -0.78, 0.045, 0.07); cape.rotation.x = 0.12; body.add(cape, soft(2.3, 0.3, 1.25, cloth, 0, 4.0, -0.08));
    const tube = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.05, 8, 24, Math.PI), toon(0x20242c)); tube.rotation.z = Math.PI; tube.position.set(0, 3.75, 0.6); const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.08, 20), steel); disc.rotation.x = Math.PI / 2; disc.position.set(0, 3.2, 0.6); body.add(tube, disc);
  }
  const extra = head.children.filter((q) => !plain.has(q));
  const hero = c.bolt ? suit(c, root, body, head, M) : null, things = c.holds ? handThings(armR.userData.hand) : null;
  const phone = box(0.55, 0.95, 0.12, 0x16181d, 0, -0.5, 0.46);
  phone.add(box(0.46, 0.8, 0.05, new THREE.MeshBasicMaterial({ color: 0x8fd8ff }), 0, 0, -0.06, 0));
  const bank = box(0.75, 1.15, 0.34, 0x2b6be0, 0, -0.55, 0.56); bank.add(box(0.5, 0.18, 0.05, new THREE.MeshBasicMaterial({ color: 0x5dff7a }), 0, 0.35, 0.2, 0), box(0.3, 0.2, 0.2, 0xd5dbe3, 0, -0.65, 0, 0.03));
  const cut = new THREE.Group(); cut.position.set(0, -0.62, 0);
  for (const q of [-1, 1]) { const b = new THREE.Group(), ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.045, 8, 16), toon(0xd23b3b)); ring.position.set(0, 0.06, 0); b.add(box(0.09, 0.62, 0.06, 0xdfe6ea, 0, -0.36, 0, 0.025), ring); b.position.x = q * 0.1; b.rotation.z = q * 0.2; cut.add(b); }
  cut.blades = cut.children.slice();
  armR.userData.hand.add(phone, bank, cut);
  const bc = document.createElement('canvas'); bc.width = 320; bc.height = 150;
  const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace;
  const battery = new THREE.Sprite(new THREE.SpriteMaterial({ map: bt, depthTest: true, toneMapped: false }));
  battery.scale.set(2.3, 1.08, 1); battery.position.y = 6.75;
  root.add(battery);
  const plate = ricePlate(); body.add(plate); const ball = football();
  root.scale.setScalar(c.scale || 1);
  scene.add(root);
  const made = { id, c, hero, things, jaw, rocket, flame, root, body, head, armL, armR, legL, legR, hat, half, eyes, tape, bank, cut, face, mats, phone, plate, ball, battery, bc, bt, skin, custom, extra, level: null };
  if (studio) studio.dress(made, M, torso);
  return made;
}
const cine = STUDIO && story.film ? (await import('./film.js')).default({ THREE, renderer, scene, camera, sun, W, H, fps, set: story.film }) : null; // the film look, only when a story asks for it
const studio = STUDIO ? (await import('./studio.js')).default({ THREE, renderer, scene, camera, story, W, H, keep: [sun, sun.target, sky, trip?.drops, trip?.xmas, town?.fire, town?.paper, ...Object.values(props), tv.g, tvLight, chair, film.g, ...Object.values(movers)], old: trip?.near, rooms: [[cinema, -70, 60], [lift, 70, 60]], movers, sun, sky, series: ['power', 'school', 'santa'].includes(story.series) ? (await import(`./${story.series}.js`)).default : null }) : null;
const cast = {};
for (const [id, c] of Object.entries(story.characters)) cast[id] = await makeCharacter(id, c);
if (cine) { cine.heaven(studio.heaven); cine.ready(cast); }

// ---------- timeline ----------
const L = timing.lines, total = timing.duration;
const events = [], shots = [], stickers = [];
story.lines.forEach((ln, i) => {
  const { start, end } = L[i], at = (k) => k === 'end' ? L[i].voiceEnd : i === 0 && !k ? -1 : start + (k || 0) * (end - start); // the first line's opening is ready on the very first frame
  for (const e of ln.do || []) for (const who of e.who === 'all' ? Object.keys(cast) : [].concat(e.who || [])) events.push({ ...e, who, t: at(e.at) });
  for (const e of ln.do || []) if (!e.who) events.push({ ...e, t: at(e.at) });
  for (const s of ln.shots || []) shots.push({ ...s, t: Math.max(0, at(s.at)) });
  for (const s of ln.stickers || []) stickers.push({ ...s, t: Math.max(0, at(s.at)), len: s.len || 1.1 });
});
events.sort((a, b) => a.t - b.t); shots.sort((a, b) => a.t - b.t);
shots.forEach((s, i) => { s.end = shots[i + 1]?.t ?? total; });

const nums = (o, keys) => Object.fromEntries(keys.map((k) => [k, o[k]]));
function stateAt(t) {
  const st = {}, world = { night: 0, power: 1, landline: 0, goal: 0, party: 0, cold: 0, dark: 0, tv: 'off', tvAt: null, tvScale: 1, tvSince: 0, chair: null, clock: -1, fireworks: 0, fireSince: 0, xmas: 0, rain: 0, zap: null, statue: 0, swarm: 0, cheer: 0, empty: 0, blackout: 0, fear: 0, props: {} };
  for (const id in cast) { const c = cast[id].c; st[id] = { x: c.pos?.[0] || 0, y: 0, rocket: 0, size: 1, trail: 0, spark: 0, smoke: 0, nobag: 0, out: 0, bites: 0, tag: null, tagColor: null, z: c.pos?.[1] || 0, turn: c.turn || 0, battery: c.battery ?? null, pose: c.pose || 'idle', face: c.face || 'smile', show: c.show !== false, phone: c.phone !== false, ball: !!c.ball, plate: false, tape: false, hair: null, hold: null, kick: null, moving: 0, since: 9, frozen: 0, prev: null }; }
  for (const e of events) {
    if (e.t > t) break;
    const k = ease((t - e.t) / (e.dur || 0.4));
    if (e.who) {
      const s = st[e.who];
      if (!s) continue;
      if (e.place) { [s.x, s.z] = e.place; s.y = 0; }
      if (e.size !== undefined) s.size = lerp(s.size, e.size, k);
      if (e.up !== undefined) s.y = lerp(s.y, e.up, e.place ? 1 : k); // height above the ground
      if (e.to) {
        const lin = clamp((t - e.t) / (e.dur || 1)), dx = e.to[0] - s.x, dz = e.to[1] - s.z;
        if (lin < 1 && Math.hypot(dx, dz) > 0.05) { s.moving = e.run ? 2 : 1; s.turn = THREE.MathUtils.radToDeg(Math.atan2(dx, dz)); }
        s.x += dx * lin; s.z += dz * lin;
      }
      if (e.turn !== undefined) s.turn = lerp(s.turn, e.turn, k);
      if (e.battery !== undefined) s.battery = s.battery === null || e.battery === null ? e.battery : lerp(s.battery, e.battery, k);
      for (const p of ['face', 'show', 'phone', 'ball', 'plate', 'tape', 'hair', 'hold', 'rocket', 'tag', 'tagColor', 'trail', 'spark', 'smoke', 'nobag', 'out', 'bites']) if (e[p] !== undefined) s[p] = e[p];
      if (e.ball !== undefined) s.kick = null;
      if (e.kick) s.kick = { to: e.kick, k: clamp((t - e.t) / (e.dur || 0.5)) };
      if (e.place) s.prev = null;
      if (e.pose) { s.prev = e.place || e.pose === s.pose ? null : s.pose; s.pose = e.pose; s.since = t - e.t; if (e.pose !== 'freeze') s.frozen = 0; }
      if (e.pose === 'freeze') { s.frozen = k; s.face = 'frozen'; s.moving = 0; }
    } else {
      for (const p of ['tv', 'tvAt', 'tvScale', 'chair']) if (e[p] !== undefined) world[p] = e[p];
      if (e.tv) world.tvSince = t - e.t;
      if (e.prop) { const q = world.props[e.prop] ||= { at: null, open: 0 }, lin = clamp((t - e.t) / (e.dur || 0.01)); q.since = t - e.t; if (e.to) { q.at = q.at ? q.at.map((v, i) => lerp(v, e.to[i], e.dur ? 1 - (1 - lin) ** 2 : 1)) : e.to; q.go = lin < 1; } if (e.open !== undefined) q.open = lerp(q.open, e.open, k); if (e.show === false) delete world.props[e.prop]; }
      if (e.giant === null) world.giant = null; else if (e.giant) { const g = world.giant ||= { x: 400, y: 0, z: 262, turn: 0, walk: 0, stride: 0, sit: 0, lean: 0, tilt: 0, eyes: 1, angry: 1, lookX: 0, lookY: 0, mouth: 0, talk: 0, armL: 0, armR: 0, spread: 0, grab: 0, cane: 1, lights: 1, bell: 0, kids: 0, kind: 0, ride: 0 }, q = e.line ? clamp((t - e.t) / (e.dur || 0.01)) : k; for (const p in e.giant) g[p] = p === 'talk' || p === 'cane' || p === 'ride' ? e.giant[p] : lerp(g[p], e.giant[p], q); } // the walking school
      if (e.car === null) world.car = null; else if (e.car) { const c = world.car ||= { x: 700, y: 0, z: 318, turn: 0, cover: 0, lamps: 0, orbit: 0, ring: 0, drift: 0, write: 0, gifts: 0, roll: 0, pitch: 0, speed: 0, smoke: 0, shiver: 0, cool: 0, snowed: 0, ride: 0 }, q = e.line ? clamp((t - e.t) / (e.dur || 0.01)) : k; for (const p in e.car) c[p] = ['cool', 'snowed', 'ride', 'ring'].includes(p) ? e.car[p] : lerp(c[p], e.car[p], q); } // Santa's car
      if (e.headFear !== undefined) world.headFear = e.headFear;
      if (e.roomEyes !== undefined) world.roomEyes = lerp(world.roomEyes ?? 1, e.roomEyes, k);
      if (e.xmas !== undefined) world.xmas = e.xmas; if (e.rain !== undefined) world.rain = lerp(world.rain, e.rain, k);
      if (e.clock !== undefined) world.clock = lerp(world.clock, e.clock, k);
      if (e.fireworks !== undefined) { world.fireworks = e.fireworks; world.fireSince = t - e.t; }
      if (e.dark !== undefined) world.dark = e.dark;
      if (e.zap) world.zap = { col: e.zap, since: t - e.t };
      for (const p of ['night', 'power', 'landline', 'goal', 'party', 'cold', 'statue', 'swarm', 'cheer', 'empty', 'blackout', 'fear']) if (e[p] !== undefined) world[p] = lerp(world[p], e[p], k);
    }
  }
  return { st, world };
}

function placeBall(ch, s) {
  const b = ch.ball; b.visible = s.ball && s.show;
  if (!b.visible) return;
  const a = THREE.MathUtils.degToRad(s.turn), f = 1.35 * (ch.c.scale || 1), from = [s.x + Math.sin(a) * f, 0.56, s.z + Math.cos(a) * f];
  if (s.pose === 'juggle') { const q = (s.since % 0.5) / 0.5; from[1] = 1.75 + 4 * q * (1 - q) * 2.1; }
  if (s.kick) { const k = s.kick.k; b.position.set(lerp(from[0], s.kick.to[0], k), lerp(from[1], s.kick.to[1], k) + 4 * k * (1 - k) * 0.9, lerp(from[2], s.kick.to[2], k)); b.rotation.x = -k * 14; }
  else { b.position.set(...from); b.rotation.set(s.moving ? s.x + s.z : s.since * 3, a, 0); }
}
const tags = {}; const tagTexture = (x, col) => tags[x + col] ||= canvasTexture(512, 256, (c) => { c.clearRect(0, 0, 512, 256); c.font = `900 170px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = 40; c.strokeStyle = '#111'; c.strokeText(x, 256, 136, 440); c.fillStyle = col; c.fillText(x, 256, 136, 440); });
const ice = new THREE.Color(0x9fdcff);
// one pose = arms [swing, sideways, elbow, forearm sideways], legs, head, height and lean
const both = (x, z = 0, e = -0.15, f = 0) => ({ aL: [x, -z, e, -f], aR: [x, z, e, f] }); // z and f above 0 point away from the body
function shape(name, since, moving, seed, t) {
  const frozen = name === 'freeze', u = frozen ? 0 : t, breathe = Math.sin(u * 2.4 + seed) * 0.03, hop = (k, h) => Math.max(0, Math.sin(Math.min(1, since * k) * Math.PI)) * h;
  const o = { ...both(breathe * 2, 0.06), leg: 0, legB: null, headX: breathe, headZ: 0, y: 0, lean: 0 }, set = (v) => Object.assign(o, v);
  if (moving) {
    const run = moving === 2, a = run ? 1.05 : 0.6, w = Math.sin(t * (run ? 15 : 8) + seed), e = run ? -1.3 : -0.35;
    return set({ aL: [w * a, -0.05, e, 0], aR: [-w * a, 0.05, e, 0], leg: -w * a, y: Math.abs(Math.cos(t * (run ? 15 : 8) + seed)) * 0.16 * moving, lean: 0.09 * moving, headX: 0 });
  }
  const b22 = Math.sin(t * 22 + seed), b26 = Math.sin(t * 26);
  switch (name) {
    case 'phone': return set({ aR: [-0.5, 0, -1.35, -0.3], aL: [-0.1, -0.05, -0.2, 0], headX: 0.28 + breathe });
    case 'wave': return set({ aR: [-2.75, 0.3, 0.05, 0.1 + Math.sin(u * 11) * 0.42], headX: 0, headZ: 0.08 });
    case 'point': return set({ aR: [-1.5, 0.04, -0.06, 0] });
    case 'cheer': return set({ ...both(-2.85, 0.2, -0.12 - 0.2 * Math.abs(Math.sin(u * 7 + seed)), 0.05), headX: 0, y: Math.abs(Math.sin(u * 7 + seed)) * 0.6 });
    case 'shock': return set({ ...both(-0.45, 0.4, -1.15, 0.35), headX: 0, y: hop(4, 0.5) });
    case 'slump': return set({ ...both(-0.28, 0, -0.2), headX: 0.1, lean: 0.2 });
    case 'juggle': { // keeps the ball in the air, one touch every half second
      const n = Math.floor(since / 0.5), hit = Math.max(0, Math.cos((since % 0.5) / 0.5 * Math.PI * 2));
      return set({ leg: n % 2 ? -hit * 0.95 : 0.05, legB: n % 2 ? 0.05 : -hit * 0.95, ...both(0.1, 0.55, -0.5), headX: 0.22, y: 0.05 + hit * 0.08 });
    }
    case 'pushup': { const d = 0.5 + 0.5 * Math.sin(u * 9 + seed); return set({ lean: 1.42, y: 0.55 + d * 0.75, ...both(-1.45 - (1 - d) * 0.5, 0.1, 0), headX: -0.7 }); }
    case 'dance': { const b = Math.sin(t * 9 + (seed % 2) * Math.PI); return set({ aL: [-2.2 + b * 0.7, -0.3, -0.5, 0], aR: [-2.2 - b * 0.7, 0.3, -0.5, 0], leg: b * 0.35, headX: 0, headZ: b * 0.14, y: Math.abs(b) * 0.35 }); }
    case 'sleep': return set({ lean: -Math.PI / 2, y: 0.6, aL: [0, -0.5 - (seed % 3) * 0.3, -0.1, 0], aR: [0, 0.5 + (seed % 2) * 0.6, -0.1, 0], headX: 0 });
    case 'kick': { const q = clamp(since / 0.35); return set({ leg: 0.3, legB: q < 1 ? lerp(0.9, -1.5, ease(q)) : lerp(-1.5, 0, ease((since - 0.35) / 0.4)), aL: [-0.6, -0.5, -0.5, 0], aR: [0.6, 0.4, -0.5, 0], lean: -0.12, headX: 0 }); }
    case 'eat': { const q = 0.5 + 0.5 * Math.sin(u * 6); return set({ aL: [-0.35, 0, -1.05, 0.3], aR: [lerp(-0.75, -1.0, q), 0, lerp(-1.0, -1.65, q), -0.45], headX: 0.12 }); }
    case 'panic': return set({ aL: [-2.5 + b22 * 0.3, -0.3, -0.55, 0], aR: [-2.5 - b22 * 0.3, 0.3, -0.55, 0], headX: 0, headZ: b22 * 0.12, y: Math.abs(b22) * 0.12, leg: b22 * 0.25 });
    case 'rage': return set({ aL: [-0.6 + b26 * 0.16, -0.12, -1.45, 0.05], aR: [-0.6 - b26 * 0.16, 0.12, -1.45, -0.05], headX: -0.05, lean: 0.12, headZ: b26 * 0.05, y: hop(4, 0.45) });
    case 'proud': return set({ ...both(0.15, 0.62, -0.3, -1.25), headX: -0.2 + breathe, lean: -0.08, y: hop(3, 0.2) }); // hands on the hips
    case 'scared': { const b = Math.sin(t * 38 + seed) * 0.05; return set({ ...both(-0.7 + b, 0.02, -1.5, -0.12), headX: 0.06, headZ: b, y: Math.abs(b) * 0.5, lean: -0.05 }); }
    case 'guilty': return set({ ...both(-0.3, 0, -1.0, -0.5), headX: 0.2, headZ: Math.sin(u * 2) * 0.06, lean: 0.06 });
    case 'lean': return set({ ...both(-0.4, 0, -0.95, -0.1), headX: -0.18 + breathe, lean: 0.22 });
    case 'mime': { const q = Math.floor(t * 3.2) % 4, b = Math.sin(t * 20) * 0.12, m = [[[-2.6, -0.4, -0.3, 0], [-0.9, 0.1, -1.0, 0]], [[-0.8, 0, -1.3, 0.3], [-2.6, 0.35, -0.3, 0]], [[-0.6, -0.6, -0.9, 0], [-1.1, 0.1, -0.7, 0]], [[-1.0, 0, -1.4, 0.2], [-0.7, 0.7, -0.8, 0]]][q];
      return set({ aL: m[0].map((v, i) => i ? v : v + b), aR: m[1].map((v, i) => i ? v : v - b), headX: 0, headZ: [0.2, -0.2, 0.12, -0.12][q], y: q % 2 * 0.2 }); }
    case 'sit': return set({ leg: -1.45, legB: -1.45, y: -0.15, ...both(-0.3, 0, -1.1) });
    case 'sitphone': return set({ leg: -1.45, legB: -1.45, y: -0.15, aL: [-0.3, 0, -1.1, 0], aR: [0, 1.0, 0, 2.3], headZ: -0.1 });
    case 'sitshock': return set({ leg: -1.45, legB: -1.45, y: hop(4, 0.4) - 0.15, ...both(-0.45, 0.3, -1.3, 0.3), headX: 0 });
    case 'sulk': return set({ leg: -1.45, legB: -1.45, y: -1.5, ...both(-0.55, 0, -1.1, -0.3), headX: 0.3 + breathe });
    case 'snip': return set({ aR: [-1.95 + Math.sin(t * 16) * 0.05, 0, -0.2, 0], aL: [-0.9, 0, -0.8, 0.1], headX: 0.1 });
    case 'ready': return set({ aL: [-1.0, -0.05, -0.7, 0], aR: [0.95, 0.05, -0.7, 0], leg: -0.75, legB: 0.7, lean: 0.42, headX: -0.4, y: -0.42 + Math.sin(u * 16 + seed) * 0.03 }); // before a race
    case 'halt': return set({ aR: [-1.62, 0.02, -0.02, 0], headX: 0.12 + breathe, lean: -0.05 }); // one hand up: stop
    case 'hold': return set({ aR: [-0.55, 0, -1.2, -0.2], aL: [-0.1, -0.05, -0.2, 0], headX: 0 }); // shows what is in the hand
    case 'fly': return set({ ...both(-2.75 + b22 * 0.08, 0.3, -0.15), leg: 0.5 + b22 * 0.2, legB: 0.25 - b22 * 0.2, headX: -0.1, headZ: b22 * 0.05 });
    case 'ears': return set({ ...both(0, 1.15, 0, 2.35), headX: 0.08, headZ: Math.sin(t * 9) * 0.1, y: Math.abs(Math.sin(t * 9)) * 0.1 }); // hands over the ears
    case 'shrug': { const q = ease(since * 4); return set({ ...both(-0.25 * q, 0.22 * q, -1.35 * q, 0.55 * q), headX: 0, headZ: 0.2 * q, y: 0.08 * q }); }
    case 'talk': return set({ aR: [-0.45 + Math.sin(u * 5) * 0.12, 0.03, -1.1 + Math.sin(u * 5 + 1) * 0.3, 0], headX: 0, headZ: Math.sin(u * 3) * 0.05 });
    case 'freeze': { const v = seed % 3; return set({ aL: [v === 0 ? -1.1 : 0.7, 0, -0.4, 0], aR: [v === 1 ? -1.9 : -1.2, 0.1, -0.4, 0], leg: 0.45, lean: 0.08, headX: 0 }); }
  }
  return o;
}
const mix = (a, b, k) => { const o = {}; a.legB ??= -a.leg; b.legB ??= -b.leg; for (const p in b) o[p] = Array.isArray(b[p]) ? b[p].map((v, i) => lerp(a[p][i], v, k)) : lerp(a[p], b[p], k); return o; };

// ---------- arms never go through a body ----------
const ARM = [ // [which part, half size, centre], measured on the model
  ['up', [0.4, 0.56, 0.42], [0, -0.26, 0]], ['fore', [0.33, 0.42, 0.35], [0, -0.3, 0]], ['hand', [0.34, 0.26, 0.33], [0, -0.2, 0.02]]];
const GRID = []; for (const x of [-1, 0, 1]) for (const y of [-1, -0.33, 0.33, 1]) for (const z of [-1, 0, 1]) if (x || z || Math.abs(y) === 1) GRID.push([x, y, z]);
const V = new THREE.Vector3(), holding = (ch) => ch.cut.visible ? [0, -1.35, 0] : ch.bank.visible ? [0, -1.1, 0.6] : null;
const solids = (ch, own) => [[ch.body, [0, 3, 0], [1, 1, 0.5]], [ch.head, [0, 0.85, -0.05], [0.84, 0.95, 0.8]], ...[ch.legL, ch.legR].map((l) => [l, [0, -0.95, 0.05], [0.47, 1, 0.5]])]
  .map(([o, c, h]) => ({ m: o.matrixWorld.clone().invert(), c, h, own }));
const resting = (ch) => [-1.43, 1.43].map((x) => ({ m: ch.body.matrixWorld.clone().invert(), c: [x, 2.75, 0], h: [0.4, 1.3, 0.42] })); // room for a hanging arm
const armSolids = (ch) => [ch.armL, ch.armR].flatMap((g) => ARM.map(([p, h, c]) => ({ m: part(g, p).matrixWorld.clone().invert(), c, h })));
const part = (g, p) => p === 'up' ? g : g.userData[p];
function depth(g, list, extra) { // how deep this arm is inside anything in the list
  g.updateMatrixWorld(true); let worst = 0;
  const test = (o, x, y, z) => { for (const q of list) { V.set(x, y, z).applyMatrix4(o.matrixWorld).applyMatrix4(q.m); const d = Math.min(q.h[0] - Math.abs(V.x - q.c[0]), q.h[1] - Math.abs(V.y - q.c[1]), q.h[2] - Math.abs(V.z - q.c[2])); if (d > worst) worst = d; } };
  for (const [p, h, c] of ARM) { const o = part(g, p); for (const [x, y, z] of GRID) test(o, c[0] + x * h[0], c[1] + y * h[1], c[2] + z * h[2]); }
  if (extra) for (const k of [0.6, 0.8, 1]) test(g.userData.hand, extra[0], extra[1] * k, extra[2]);
  return worst;
}
const setArm = (g, a) => { g.rotation.set(a[0], 0, a[1]); g.userData.fore.rotation.set(a[2], 0, a[3]); };
const SLACK = 0.035; // touching is fine, going in is not
function keepOut(list) {
  for (const ch of list) ch.root.updateMatrixWorld(true);
  const done = [], bodies = list.map((ch) => solids(ch)), log = globalThis.armLog;
  list.forEach((ch, n) => {
    const near = list.filter((c, j) => j > n && c.root.position.distanceTo(ch.root.position) < 7);
    const rest = done.concat(near.flatMap(resting), bodies.filter((_, j) => j !== n && list[j].root.position.distanceTo(ch.root.position) < 7).flat());
    for (const g of [ch.armL, ch.armR]) {
      const side = g.userData.side, want = [...g.userData.want], extra = side > 0 ? holding(ch) : null;
      let a = want; setArm(g, a);
      const slide = (make, all) => { // the smallest change that gets the arm out
        if (depth(g, all, extra) <= SLACK) return true;
        let lo = 0, hi = null; for (let k = 1; k <= 12; k++) { setArm(g, make(k / 12)); if (depth(g, all, extra) <= SLACK) { hi = k / 12; break; } lo = k / 12; }
        if (hi === null) { setArm(g, a); return false; }
        for (let i = 0; i < 6; i++) { const m = (lo + hi) / 2; setArm(g, make(m)); if (depth(g, all, extra) <= SLACK) hi = m; else lo = m; }
        a = make(hi); setArm(g, a); return true;
      };
      const from = a; slide((k) => [from[0], from[1] + side * k * 0.7, from[2], from[3]], bodies[n]); // first away from the own body
      const all = bodies[n].concat(rest), b = a, down = [0, side * 0.03, -0.1, 0], up = [-2.95, side * 0.02, -0.1, 0], raised = b[0] < -1.6;
      slide((k) => b.map((v, i) => lerp(v, (raised ? up : down)[i], k)), all) || slide((k) => b.map((v, i) => lerp(v, (raised ? down : up)[i], k)), all); // then away from other people
      if (log) log.push([ch.id, side, depth(g, all, extra)]);
    }
    done.push(...armSolids(ch));
  });
}
function pose(ch, s, t) {
  const seed = ch.id.charCodeAt(0) + ch.id.charCodeAt(ch.id.length - 1), frozen = s.pose === 'freeze';
  const ride = /^bike/.test(s.hold || ''); let o = shape(s.pose, s.since, ride ? 0 : s.moving, seed, t); // on the motorbike the legs do not run
  if (s.prev && s.since < 0.16 && !s.moving) o = mix(shape(s.prev, 9, 0, seed, t), o, ease(s.since / 0.16)); // glide from the last pose into this one
  const { aL, aR, leg, legB, headX, headZ, y, lean } = o;
  ch.root.position.set(s.x, s.y, s.z); if (s.size !== 1 || ch.sized) { ch.root.scale.setScalar((ch.c.scale || 1) * s.size); ch.sized = true; }
  const lb = s.tag + '|' + s.tagColor; if (s.tag && ch.label !== lb) { ch.label = lb; ch.tagMesh ||= (() => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, toneMapped: false })); m.scale.set(3.4, 1.7, 1); ch.root.add(m); return m; })(); ch.tagMesh.material.map = tagTexture(s.tag, s.tagColor || '#ffd52e'); ch.tagMesh.material.needsUpdate = true; } if (ch.tagMesh) { ch.tagMesh.visible = !!s.tag; ch.tagMesh.position.y = 7.5 + Math.sin(t * 3 + seed) * 0.08; }
  ch.rocket.visible = !!s.rocket; if (ch.rocket.strap) ch.rocket.strap.visible = !!s.rocket;
  if (ch.flame) { ch.flame.visible = s.rocket > 1; ch.flame.children.forEach((m, i) => { if (i < 3) m.scale.set(1, 0.8 + 0.25 * Math.sin(t * 47 + i * 2), 1); else if (m.isSprite) { const k = (t * 1.7 + i * 0.137) % 1; m.position.set(Math.sin(i * 2.4) * k * 1.7, -1.5 - k * 7, Math.cos(i * 2.4) * k * 1.7); m.scale.setScalar(0.7 * (1 - k) + 0.05); } }); }
  ch.root.rotation.y = THREE.MathUtils.degToRad(s.turn);
  if (ch.hero) heroDraw(ch, s, t);
  ch.root.visible = s.show;
  ch.body.position.y = y; ch.body.rotation.x = lean;
  ch.armL.userData.want = aL; ch.armR.userData.want = aR; setArm(ch.armL, aL); setArm(ch.armR, aR); // keepOut() may move them
  ch.legL.rotation.x = leg; ch.legR.rotation.x = legB ?? -leg;
  ch.plate.visible = s.plate; placeBall(ch, s);
  ch.head.rotation.set(headX, 0, headZ);
  ch.phone.visible = s.phone; ch.bank.visible = s.hold === 'powerbank'; ch.cut.visible = s.hold === 'scissors'; ch.cut.blades.forEach((b, i) => { b.rotation.z = (i ? 1 : -1) * (0.16 + 0.14 * Math.sin(t * 22)); });
  ch.half.visible = s.hair === 'half'; ch.hat.visible = !ch.half.visible && s.hair !== 'none'; ch.tape.visible = !!s.tape;
  let f = s.face;
  if (!['frozen', 'laugh', 'shock', 'proud'].includes(f) && (t + seed * 0.37) % 3.1 < 0.12) f = 'blink';
  if (f === 'talk' && Math.sin(t * 17) < -0.2) f = 'smile';
  const li = L.findIndex((l) => t >= l.start && t < l.voiceEnd);
  if (li >= 0 && [].concat(story.lines[li].by || []).includes(ch.id) && !frozen) { // this character is speaking: the lips follow the voice
    const loud = job.lips ? job.lips[Math.round(t * fps)] || 0 : L[li].hits ? (L[li].hits.some((h) => t - L[li].start >= h && t - L[li].start < h + 0.17) ? 1 : 0) : 0.5 + 0.5 * Math.sin(t * 24);
    f = (f === 'talk' ? 'smile' : f) + (loud > 0.22 ? (story.lines[li].loud > 1 ? '!' : '+') : ''); if (f === 'blink+' || f === 'blink!') f = s.face + f.at(-1);
    ch.head.rotation.x -= Math.min(1, loud) * 0.07;
  }
  const map = ch.custom && !frozen ? ch.custom : studio ? studio.face(ch, f) : faceTexture(ch.skin, f, !!ch.c.glasses, ch.c.mask);
  if (ch.face.map !== map) { ch.face.map = map; ch.face.needsUpdate = true; }
  if (ch.jaw) ch.jaw.position.y = f.endsWith('!') ? -0.2 : f.endsWith('+') ? -0.1 : 0; // the steel jaw talks
  ch.eyes.visible = dark > 0.5 && !ch.jaw; if (ch.eyes.visible) { const e = eyesTexture(s.tape ? f.replace(/[+!]$/, '') : f); if (ch.eyes.material.map !== e) { ch.eyes.material.map = e; ch.eyes.material.needsUpdate = true; } }
  for (const [m, base] of ch.mats) m.color.copy(base).lerp(ice, s.frozen * 0.62);
  if (studio) studio.move(ch, s, t, leg);
  ch.battery.visible = s.battery !== null;
  if (s.battery !== null && Math.round(s.battery) !== ch.level) { ch.level = Math.round(s.battery); batteryDraw(ch.bc.getContext('2d'), ch.level); ch.bt.needsUpdate = true; }
  const low = s.battery !== null && s.battery <= 10 && !frozen ? 1 + Math.sin(t * 10) * 0.06 : 1;
  ch.battery.scale.set(2.3 * low, 1.08 * low, 1);
  ch.battery.position.y = 6.75 + y;
}

// distance, look height, camera height, field of view
const CAM = { face: [8.6, 4.9, 5.0, 36], close: [10, 4.6, 5.1, 38], medium: [12.5, 3.9, 5.2, 38], full: [16, 3.6, 5, 38], low: [10, 4.6, 1.1, 42], wide: [19.5, 3.6, 6.5, 42], top: [20, 2, 20, 44], prop: [6.2, 2.7, 3.6, 36] };
function aim(shot, t, st) {
  const [d0, ly, cy, fov] = CAM[shot.cam || 'medium'];
  let x, z, turn = 0, sc = 1, up = shot.base || 0;
  if (Array.isArray(shot.on)) [x, z] = shot.on;
  else { const s = st[shot.on]; sc = (cast[shot.on].c.scale || 1) * (shot.grow === false ? 1 : s.size); x = s.x; z = s.z; up = s.y; turn = shot.fixed === undefined ? s.turn : shot.fixed; }
  const k = clamp((t - shot.t) / Math.max(0.01, shot.end - shot.t)), push = shot.push ?? 0.08;
  const d = (shot.dist || d0) * (shot.back ?? story.back ?? 1) * (1 - push * (shot.steady ? k : ease(k))), a = THREE.MathUtils.degToRad(turn + (shot.yaw ?? 18) + (shot.orbit || 0) * (shot.steady ? k : ease(k)));
  const m = shot.steady ? k : ease(k), side = (shot.slide || 0) * (m - 0.5); x += Math.cos(a) * side; z -= Math.sin(a) * side; // slide: metres sideways, rise: camera up, tilt: look up, roll: degrees
  camera.position.set(x + Math.sin(a) * d, up + ((shot.height ?? cy) + (shot.rise || 0) * m) * sc, z + Math.cos(a) * d);
  camera.fov = shot.fov || fov;
  camera.lookAt(x, up + ((shot.look ?? ly) + (shot.tilt || 0) * m) * sc, z); if (shot.zoom) camera.fov *= lerp(1, shot.zoom, 1 - (1 - clamp((t - shot.t - (shot.zoomAt ?? 0.12)) / 0.16)) ** 3); if (shot.lean) camera.rotation.z += THREE.MathUtils.degToRad(shot.lean); // zoom: a crash zoom, 0.6 = much closer; lean: a tilted picture
  if (shot.roll) camera.rotation.z += THREE.MathUtils.degToRad(shot.roll) * (m - 0.5);
  const kick = (t - shot.t) < 0.2 && shot.kick ? (1 - (t - shot.t) / 0.2) * 0.05 : 0;
  camera.rotation.z += kick;
  if (shot.shake) { camera.rotation.z += Math.sin(t * 71) * 0.012 * shot.shake; camera.rotation.x += Math.sin(t * 93) * 0.006 * shot.shake; }
  camera.updateProjectionMatrix();
  sun.target.position.set(x, 0, z);
  sun.position.set(x + 16, 34, z + 22);
}
const daySky = new THREE.Color(0x58b7ec), nightSky = new THREE.Color(0x111b3d);

// ---------- captions and stickers ----------
function outlined(text, x, y, size, fill, weight = 900) {
  ctx.font = `${weight} ${size}px ${FONT}`;
  ctx.lineJoin = 'round'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = size * 0.24; ctx.strokeStyle = '#111'; ctx.strokeText(text, x, y + size * 0.05);
  ctx.fillStyle = fill; ctx.fillText(text, x, y);
}
function chunkLine(i) {
  if (story.captions === 'word') { // one word at a time, like the short reels
    const { start, voiceEnd, hits } = L[i], ws = story.lines[i].text.split(/\s+/), ks = story.lines[i].keys || [];
    if (hits) return hits.map((h, j) => ({ text: ws[j % ws.length], key: true, big: true, t: start + h, end: start + (hits[j + 1] ?? h + 0.5) - 0.03 }));
    const len = ws.map((w) => w.length + (/[.,!?]$/.test(w) ? 4 : 2)), sum = len.reduce((a, b) => a + b, 0); let t = start;
    return ws.map((w, j) => { const o = { text: w.replace(/[.,]+$/, ''), key: ks.some((k) => w.includes(k)), t, end: t + (voiceEnd - start) * len[j] / sum }; t = o.end; return o; });
  }
  const words = story.lines[i].text.split(/\s+/), keys = story.lines[i].keys || [], { start, voiceEnd } = L[i];
  const groups = []; let cur = [];
  for (const w of words) {
    ctx.font = `900 ${H * 0.041}px ${FONT}`;
    if (cur.length && ctx.measureText([...cur, w].join(' ')).width > W * 0.84) { groups.push(cur); cur = []; }
    cur.push(w);
    if (cur.length >= 3 || /[.,!?]$/.test(w)) { groups.push(cur); cur = []; }
  }
  if (cur.length) groups.push(cur);
  const len = groups.map((g) => g.join('').length + (/[.,!?]$/.test(g.at(-1)) ? 4 : 1)), sum = len.reduce((a, b) => a + b, 0);
  let t = start;
  return groups.map((g, j) => { const o = { text: g.join(' '), key: g.some((w) => keys.some((k) => w.includes(k))), t, end: t + (voiceEnd - start) * len[j] / sum }; t = o.end; return o; });
}
const voiceColour = (l) => typeof l.by === 'string' ? story.characters[l.by]?.caption : null;
const captions = story.lines.flatMap((l, i) => chunkLine(i).map((c) => ({ ...c, y: l.captionY, fill: voiceColour(l) })));
// ---------- end card: "outro": {"title", "like", "follow", "note", "len"} ----------
function endCard(t) {
  const o = story.outro, q = t - timing.card, U = H / 1920, X0 = (W - 1080 * U) / 2, k = ease(q / 0.25), pop = (d) => { const v = clamp((q - d) / 0.22); return v < 1 ? v * (1.7 - 0.7 * v) : 1; }, beat = 1 + 0.045 * Math.max(0, Math.sin(q * 7));
  ctx.save(); ctx.filter = `blur(${10 * U * k}px)`; ctx.drawImage(gl, -30 * U, -30 * U, W + 60 * U, H + 60 * U); ctx.restore();
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgba(10,14,48,${0.82 * k})`); g.addColorStop(1, `rgba(120,12,28,${0.82 * k})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const at = (x, y, s, f) => { if (s <= 0) return; ctx.save(); ctx.translate(X0 + x * U, y * U); ctx.scale(s * U, s * U); f(); ctx.restore(); };
  const word = (s, size, col, max = 860) => { ctx.font = `900 ${size}px ${FONT}`; const z = Math.min(1, max / ctx.measureText(s).width); outlined(s, 0, 0, size * z, col); };
  const bolt = (z, col) => { ctx.beginPath(); [[0.15, 1], [-0.55, -0.12], [-0.08, -0.12], [-0.25, -1], [0.55, 0.22], [0.08, 0.22], [0.42, 1]].forEach(([x, y], i) => ctx[i ? 'lineTo' : 'moveTo'](x * z, -y * z)); ctx.closePath(); ctx.lineJoin = 'round'; ctx.lineWidth = z * 0.22; ctx.strokeStyle = '#111'; ctx.stroke(); ctx.fillStyle = col; ctx.fill(); };
  at(540, 400, pop(0) * beat, () => bolt(150, '#ffd52e'));
  at(540, 690, pop(0.1), () => word(o.title, 118, '#ffd52e'));
  const pill = (y, d, col, s, icon) => at(540, y, pop(d) * beat, () => { ctx.beginPath(); ctx.roundRect(-350, -82, 700, 164, 82); ctx.lineWidth = 16; ctx.strokeStyle = '#111'; ctx.stroke(); ctx.fillStyle = col; ctx.fill(); ctx.save(); ctx.translate(-250, 0); icon(); ctx.restore(); ctx.translate(55, 0); word(s, 70, '#fff', 470); });
  pill(900, 0.25, '#e5243b', o.like || 'ലൈക്ക് ചെയ്യൂ', () => { ctx.beginPath(); ctx.moveTo(0, 46); ctx.bezierCurveTo(-92, -14, -46, -76, 0, -30); ctx.bezierCurveTo(46, -76, 92, -14, 0, 46); ctx.fillStyle = '#fff'; ctx.fill(); });
  pill(1110, 0.4, '#1f6fe5', o.follow || 'ഫോളോ ചെയ്യൂ', () => { ctx.fillStyle = '#fff'; ctx.fillRect(-42, -10, 84, 20); ctx.fillRect(-10, -42, 20, 84); });
  if (o.note) at(540, 1330, pop(0.55), () => word(o.note, 62, '#fff'));
  at(540, 1440, pop(0.65), () => word(o.name || 'Power Naadu | പവർ നാട്', 46, '#9fd4ff'));
}
// ---------- a list on the whole screen while a shot runs: "card": {"title", "rows": [[text, letter, colour]], "mark": row number} ----------
function listCard(o, q) {
  const U = H / 1920, X0 = (W - 1080 * U) / 2, k = ease(q / 0.2), n = o.rows.length, rh = Math.min(150, 940 / n), top = 330;
  ctx.save(); ctx.filter = `blur(${12 * U}px)`; ctx.drawImage(gl, -30 * U, -30 * U, W + 60 * U, H + 60 * U); ctx.restore(); ctx.fillStyle = 'rgba(12,14,52,.72)'; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(X0, 0); ctx.scale(U, U); const z = 0.94 + 0.06 * k + q * 0.012; ctx.translate(540, 800); ctx.scale(z, z); ctx.translate(-540, -800);
  ctx.beginPath(); ctx.roundRect(70, top - 170, 940, n * rh + 210, 44); ctx.fillStyle = '#1b2160'; ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = '#ffd52e'; ctx.stroke();
  const word = (s, x, y, size, col, al, max) => { ctx.font = `900 ${size}px ${FONT}`; ctx.textAlign = al; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(s, x, y, max); };
  word(o.title, 540, top - 90, 78, '#ffd52e', 'center', 860);
  o.rows.forEach(([a, b, col], i) => { const v = ease((q - 0.05 - i * 0.07) / 0.18), y = top + rh * (i + 0.5), hot = o.mark === i + 1 && q > (o.markAt ?? 0.7); if (v <= 0) return; ctx.save(); ctx.globalAlpha = v; ctx.translate((1 - v) * 160, 0); ctx.beginPath(); ctx.roundRect(110, y - rh * 0.43, 860, rh * 0.86, 22); ctx.fillStyle = hot ? '#c8202c' : i % 2 ? '#2a3180' : '#242a70'; ctx.fill(); word(a, 150, y + 4, rh * 0.46, '#fff', 'left', 600); ctx.beginPath(); ctx.arc(890, y, rh * 0.36, 0, 7); ctx.fillStyle = col; ctx.fill(); word(b, 890, y + 5, rh * 0.5, '#111', 'center', rh * 0.6); ctx.restore(); });
  if (o.mark && q > (o.markAt ?? 0.7)) { const y = top + rh * (o.mark - 0.5), v = clamp((q - (o.markAt ?? 0.7)) / 0.16); ctx.beginPath(); ctx.ellipse(540, y, 470 * (1.5 - 0.5 * v), rh * 0.62 * (1.5 - 0.5 * v), -0.03, 0, 7); ctx.lineWidth = 14; ctx.strokeStyle = `rgba(255,80,70,${v})`; ctx.stroke(); }
  ctx.restore();
}
function overlay(t) {
  if (story.outro && t >= timing.card) return endCard(t);
  const on = shots.findLast((s) => s.t <= t + 1e-6); if (on?.card) listCard(on.card, t - on.t);
  const c = captions.find((g) => t >= g.t && t < g.end);
  if (c && job.captions) {
    const pop = 1 + 0.12 * (1 - clamp((t - c.t) / 0.1));
    let size = H * (c.big ? 0.06 : c.fill && c.key ? 0.048 : 0.041);
    ctx.font = `900 ${size}px ${FONT}`;
    size *= Math.min(1, W * 0.86 / ctx.measureText(c.text).width) * pop;
    outlined(c.text, W / 2, H * (c.y ?? story.captionY ?? (story.captions === 'word' ? 0.64 : 0.725)), size, c.fill || (c.key ? '#ffd52e' : '#fff'));
  }
  for (const s of stickers) if (t >= s.t && t < s.t + s.len) {
    const k = clamp((t - s.t) / 0.16), pop = k < 1 ? 0.4 + 0.75 * k : 1.0;
    outlined(s.text, W * (s.x ?? 0.5), H * (s.y ?? 0.2), H * (s.size || 0.07) * pop, s.color || '#ffd52e');
  }
}

// ---------- draw one frame ----------
const haze = Object.assign(document.createElement('canvas'), { width: Math.round(W / 4), height: Math.round(H / 4) }).getContext('2d');
function draw(t, sub) {
  if (cine && sub === undefined) { const end = shots.find((s) => s.t > t + 1e-6)?.t ?? 1e9; for (let k = 1; k < cine.N; k++) draw(cine.when(t, k, end), k); } // the same picture at the next small moments
  const { st, world } = stateAt(t);
  dark = world.dark; const live = dark < 0.5;
  for (const id in cast) pose(cast[id], st[id], t);
  keepOut(Object.values(cast).filter((c) => c.root.visible));
  for (const id in cast) if (cast[id].things) thingsDraw(cast[id], st[id], t);
  const shot = shots.findLast((s) => s.t <= t + 1e-6) || shots[0];
  aim(shot, t, st);
  const n = world.night; cinema.back.visible = camera.position.z < 72.5;
  scene.background = daySky.clone().lerp(nightSky, n);
  scene.fog = new THREE.Fog(scene.background, 60, 190);
  sun.intensity = lerp(2.6, 1.35, n); sun.color.set(0xfff4e0).lerp(new THREE.Color(0xb4c6ff), n);
  sky.intensity = lerp(1.7, 1.35, n); sky.color.set(0xffffff).lerp(new THREE.Color(0xa9b8f0), n);
  const lit = new THREE.Color(n > 0.4 ? (world.power > 0.5 && live ? 0xffd873 : 0x1a2340) : 0xbfe3f2);
  windowGlow.color.copy(lit);
  for (const m of lamp) m.color.set(n > 0.4 ? (world.power > 0.5 && live ? 0xffe9a0 : 0x3a4256) : 0xf4f0dc);
  props.landline.visible = world.landline > 0.5; props.goal.visible = world.goal > 0.5; props.party.visible = world.party > 0.5;
  tv.g.visible = !!world.tvAt && !shot.hideTv; chair.visible = !!world.chair;
  if (world.tvAt) { tv.g.position.set(world.tvAt[0], 0, world.tvAt[1]); tv.g.scale.setScalar(world.tvScale); tvLight.position.set(world.tvAt[0], 4.4 * world.tvScale, world.tvAt[1] + 1.5 * world.tvScale); const on = live ? world.tv : 'off'; tvDraw(tv.c, on, world.tvSince, t); tv.tex.needsUpdate = true; tvLight.intensity = (on === 'off' ? 0 : on === 'credits' ? 12 : 26 + Math.sin(t * 13) * 4) * world.tvScale ** 2; }
  else tvLight.intensity = 0;
  if (world.chair) chair.position.set(world.chair[0], 0, world.chair[1]);
  bulbs.forEach((m, i) => live ? m.color.setHSL(((i * 0.17 + Math.floor(t * 4) * 0.23) % 1), 0.95, 0.6) : m.color.set(0x23242b));
  if (!live) { sun.intensity = 0.16; sky.intensity = 0.2; scene.background.set(0x05070f); scene.fog.color.set(0x05070f); tvLight.intensity = 0; }
  if (live && world.party > 0.5 && n > 0.4 && shot.on !== undefined && (Array.isArray(shot.on) ? shot.on[0] : st[shot.on].x) < 2) sky.color.lerp(new THREE.Color().setHSL((Math.floor(t * 4) * 0.23) % 1, 0.9, 0.7), 0.55);
  const showing = !!world.tvAt && live && world.tv === 'film'; film.g.visible = showing; const pic = showing ? film.to.texture : tv.tex;
  if (tv.screen.map !== pic) { tv.screen.map = pic; tv.screen.needsUpdate = true; }
  if (showing && !shot.hideTv) shootFilm(world.tvSince, t);
  if (REAL) scene.environmentIntensity = live ? lerp(0.34, 0.22, n) : 0.03;
  if (trip) { const on = Array.isArray(shot.on) ? [shot.on[0], 0, shot.on[1]] : [st[shot.on].x, 0, st[shot.on].z]; trip.draw(world, t, n, live, on); if (live && n < 0.6) scene.fog.color.set(world.rain > 0.5 ? 0x8f9ba8 : 0xd5f0fb); }
  if (town) {
    const o = Array.isArray(shot.on) ? [shot.on[0], shot.base || 0, shot.on[1]] : [st[shot.on].x, st[shot.on].y, st[shot.on].z]; town.draw(world, t, n, live, o);
    if (live && n > 0.4) { sun.intensity = 1.0; sky.intensity = 0.85 + town.flash * 0.7; sky.color.set(0xb4bcf5); sky.groundColor.set(0x7a6468); scene.fog.color.set(0x2a2458); scene.fog.near = 45; scene.fog.far = 230; scene.environmentIntensity = 0.16; }
  }
  if (studio) { studio.frame(world, t, live, Array.isArray(shot.on) ? [shot.on[0], 0, shot.on[1]] : [st[shot.on].x, 0, st[shot.on].z]); if (cine) { cine.before(sub || 0, t); studio.mirror(cine.target); cine.add(sub || 0, t, studio.sky, live ? 1 : 0.1); if (sub !== undefined) return; cine.finish(t); } else studio.mirror(); } else renderer.render(scene, camera);
  ctx.drawImage(gl, 0, 0, W, H);
  if (world.cold > 0.01) { ctx.save(); ctx.globalAlpha = 0.5 * world.cold; ctx.globalCompositeOperation = 'color'; ctx.fillStyle = '#4a86d8'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  if (town) { // bright things glow, and the corners get a little darker
    haze.filter = 'brightness(.58) contrast(2.9) blur(7px)'; haze.drawImage(gl, 0, 0, haze.canvas.width, haze.canvas.height);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = studio ? 0.26 : lerp(0.12, 0.5, n); ctx.drawImage(haze.canvas, 0, 0, W, H); ctx.restore();
    const v = ctx.createRadialGradient(W / 2, H * 0.5, H * 0.32, W / 2, H * 0.5, H * 0.62); v.addColorStop(0, 'rgba(0,0,20,0)'); v.addColorStop(1, 'rgba(0,0,20,.45)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  }
  if (shot.memory) { // a memory: faded, cool, soft at the edges
    ctx.save(); ctx.globalCompositeOperation = 'saturation'; ctx.globalAlpha = 0.72; ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = 0.6; ctx.fillStyle = '#5a9be8'; ctx.fillRect(0, 0, W, H); ctx.restore();
    const v = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.24, W / 2, H * 0.45, H * 0.6); v.addColorStop(0, 'rgba(225,238,255,0)'); v.addColorStop(1, 'rgba(225,238,255,.6)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  }
  if (world.zap && world.zap.since < 0.3) { ctx.save(); ctx.globalAlpha = 0.7 * (1 - world.zap.since / 0.3); ctx.fillStyle = world.zap.col; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  overlay(t);
}
const blob = (q) => new Promise((r) => out.toBlob(r, 'image/jpeg', q));
async function send(path, body) { const r = await fetch(path, { method: 'POST', body }); if (!r.ok) throw new Error(await r.text()); }

try {
  await document.fonts.ready;
  const dbg = renderer.getContext().getExtension('WEBGL_debug_renderer_info');
  await send('/api/log', 'Drawing with: ' + (dbg ? renderer.getContext().getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown'));
  const times = job.stills || Array.from({ length: job.frames }, (_, i) => i / fps);
  for (let i = 0; i < times.length; i++) {
    draw(times[i]);
    await send('/api/frame?i=' + i, await blob(0.94));
    if (i % 15 === 0) $('s').textContent = `Frame ${i} of ${times.length}`;
  }
  $('s').textContent = 'Done. You can close this window.';
  await send('/api/done', '');
} catch (e) { $('s').textContent = e.message; await fetch('/api/error', { method: 'POST', body: String(e.stack || e) }); }
