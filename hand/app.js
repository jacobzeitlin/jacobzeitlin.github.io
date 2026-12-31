import * as THREE from './vendor/three.min.js';
import { bones, label } from './bones.js';

const $ = id => document.getElementById(id), canvas = $('stage'), status = $('status');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); }
catch (e) { status.textContent = 'This browser could not start 3D graphics. Try updating iOS or closing other tabs.'; throw e; }
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(28, 1, 0.1, 60), hand = new THREE.Group();
scene.add(hand, new THREE.HemisphereLight(0xeaf6ff, 0xa98672, 1.7));
const light = (hex, power, ...at) => { const l = new THREE.DirectionalLight(hex, power); l.position.set(...at); scene.add(l); };
light(0xfff3e0, 2.6, -3, 4, 5); light(0xcfe6e6, 1.0, 3, -2, 5); light(0xffffff, 1.2, 1, 3, -5);

/* ---------- drawing: only when something changes ---------- */
let queued = false;
const draw = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
const HOME = { palm: new THREE.Quaternion(), back: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI, 0)) };
const view = { dist: 8, x: 0, y: 0 }, spin = { x: 0, y: 0 };
let fit = 8, glide = null, last = 0;
function frame(t) {
  queued = false;
  const dt = Math.min(50, t - last || 16); last = t;
  if (glide) {
    const k = Math.min(1, (glide.t += dt) / 450), e = 1 - (1 - k) ** 3;
    hand.quaternion.slerpQuaternions(glide.q0, glide.q1, e);
    for (const a of ['dist', 'x', 'y']) view[a] = glide.v0[a] + (glide.v1[a] - glide.v0[a]) * e;
    if (k === 1) glide = null; else draw();
  } else if (!fingers.size && Math.hypot(spin.x, spin.y) > 0.01) {
    turn(spin.x * dt, spin.y * dt); const f = 0.995 ** dt; spin.x *= f; spin.y *= f; draw();
  }
  camera.position.set(0, 0, view.dist); hand.position.set(view.x, view.y, 0);
  renderer.render(scene, camera);
}
function goTo(q, v) {
  spin.x = spin.y = 0;
  if (calm.matches) { hand.quaternion.copy(q); Object.assign(view, v); glide = null; }
  else glide = { t: 0, q0: hand.quaternion.clone(), q1: q.clone(), v0: { ...view }, v1: v };
  last = performance.now(); draw();
}

/* ---------- framing: how far back, and where, to show the whole hand from a given side ---------- */
let hull = [], room = { w: 1, h: 1 };                            // sampled surface points; free pixels between the panels
function frameFor(q) {
  const pts = hull.map(p => p.clone().applyQuaternion(q)), f = stage.h / (2 * Math.tan(THREE.MathUtils.degToRad(14))), out = { dist: 9, x: 0, y: 0 };
  if (!pts.length) return out;
  for (let i = 0; i < 8; i++) {
    let l = 1e9, r = -1e9, b = 1e9, t = -1e9;
    for (const p of pts) { const k = f / (out.dist - p.z), x = (p.x + out.x) * k, y = (p.y + out.y) * k; l = Math.min(l, x); r = Math.max(r, x); b = Math.min(b, y); t = Math.max(t, y); }
    out.x -= (l + r) / 2 * out.dist / f; out.y -= (b + t) / 2 * out.dist / f;
    out.dist *= Math.max((r - l) / (room.w * 0.9), (t - b) / (room.h * 0.94));
  }
  return out;
}

/* ---------- layout: keep the hand centred between header and footer ---------- */
let stage = { w: 1, h: 1 };
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
  const foot = $('bottom').getBoundingClientRect(), side = foot.width < w * 0.7;
  const box = side ? { l: foot.right, t: 0, r: w, b: h } : { l: 0, t: $('top').getBoundingClientRect().bottom - 18, r: w, b: foot.top };
  const bw = Math.max(80, box.r - box.l), bh = Math.max(80, box.b - box.t), old = fit;
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.setViewOffset(w, h, w / 2 - (box.l + box.r) / 2, h / 2 - (box.t + box.b) / 2, w, h);
  stage = { w, h };
  room = { w: bw, h: bh }; fit = frameFor(HOME.palm).dist;
  if (glide) glide.v1.dist *= fit / old;
  view.dist *= fit / old; draw();
}
new ResizeObserver(resize).observe(canvas); new ResizeObserver(resize).observe($('bottom'));

/* ---------- touch: one finger turns, two fingers zoom, move and twist ---------- */
const fingers = new Map(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), dq = new THREE.Quaternion();
const spinAbout = (axis, a) => hand.quaternion.premultiply(dq.setFromAxisAngle(axis, a)).normalize();
const turn = (dx, dy) => { spinAbout(Y, dx * 0.0085); spinAbout(X, dy * 0.0085); };
const unitsPerPx = () => 2 * view.dist * Math.tan(THREE.MathUtils.degToRad(14)) / stage.h;
const zoom = k => { view.dist = Math.min(fit * 1.6, Math.max(fit * 0.16, view.dist / k)); };
const pair = () => { const [a, b] = [...fingers.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.hypot(a.x - b.x, a.y - b.y) || 1, a: Math.atan2(b.y - a.y, b.x - a.x) }; };
function zoomAt(k, cx, cy) {        // zoom around a point on screen
  const v = camera.view, u = unitsPerPx(), px = (cx - stage.w / 2 + v.offsetX) * u, py = -(cy - stage.h / 2 + v.offsetY) * u, d = view.dist;
  zoom(k); const s = view.dist / d; view.x = px * s - (px - view.x); view.y = py * s - (py - view.y); limit();
}
const limit = () => { view.x = Math.max(-1.3, Math.min(1.3, view.x)); view.y = Math.max(-1.6, Math.min(1.6, view.y)); };
let tap = null;
canvas.addEventListener('pointerdown', e => {
  if (e.button) return;
  try { canvas.setPointerCapture(e.pointerId); } catch {}
  glide = null; spin.x = spin.y = 0;
  tap = fingers.size ? null : { x: e.clientX, y: e.clientY, t: e.timeStamp };
  fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, t: e.timeStamp });
});
canvas.addEventListener('pointermove', e => {
  const p = fingers.get(e.pointerId); if (!p) return;
  if (tap && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) > 8) tap = null;
  if (fingers.size === 1) {
    const dx = e.clientX - p.x, dy = e.clientY - p.y, dt = Math.max(1, e.timeStamp - p.t);
    if (!tap) { turn(dx, dy); spin.x = spin.x * 0.6 + dx / dt * 0.4; spin.y = spin.y * 0.6 + dy / dt * 0.4; }
    Object.assign(p, { x: e.clientX, y: e.clientY, t: e.timeStamp });
  } else if (fingers.size === 2) {
    const a = pair(); Object.assign(p, { x: e.clientX, y: e.clientY, t: e.timeStamp }); const b = pair();
    view.x += (b.x - a.x) * unitsPerPx(); view.y -= (b.y - a.y) * unitsPerPx(); limit();
    zoomAt(b.d / a.d, b.x, b.y);
    let r = b.a - a.a; if (r > Math.PI) r -= 2 * Math.PI; if (r < -Math.PI) r += 2 * Math.PI; spinAbout(Z, -r);
  }
  draw();
});
const lift = e => {
  const p = fingers.get(e.pointerId); if (!fingers.delete(e.pointerId)) return;
  if (fingers.size || e.timeStamp - p.t > 60 || calm.matches) spin.x = spin.y = 0;
  if (tap && e.type === 'pointerup' && e.timeStamp - tap.t < 600) pick(tap.x, tap.y);
  tap = null; last = performance.now(); draw();
};
canvas.addEventListener('pointerup', lift); canvas.addEventListener('pointercancel', lift);
canvas.addEventListener('wheel', e => { e.preventDefault(); glide = null; zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX, e.clientY); draw(); }, { passive: false });
for (const n of ['gesturestart', 'gesturechange']) document.addEventListener(n, e => e.preventDefault(), { passive: false });
canvas.addEventListener('keydown', e => {
  const k = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20] }[e.key];
  if (k) turn(...k); else if (e.key === '+' || e.key === '=') zoom(1.15); else if (e.key === '-') zoom(1 / 1.15); else return;
  glide = null; e.preventDefault(); draw();
});

/* ---------- picking and highlighting ---------- */
const parts = {}, ray = new THREE.Raycaster(); let chosen = null, skin, veil, nails, mode = 'clear';
function pick(cx, cy) {
  const list = Object.values(parts), at = new THREE.Vector2(); hand.updateMatrixWorld(true);
  for (const r of [0, 7, 14]) for (let i = 0; i < (r ? 8 : 1); i++) {     // a fingertip is wide: look nearby too
    at.set((cx + r * Math.cos(i * Math.PI / 4)) / stage.w * 2 - 1, 1 - (cy + r * Math.sin(i * Math.PI / 4)) / stage.h * 2);
    ray.setFromCamera(at, camera); const hit = ray.intersectObjects(list, false)[0];
    if (hit) return choose(hit.object.userData.id);
  }
  choose(null);
}
function choose(id) {
  if (chosen) { const m = parts[chosen].material; m.color.set(0xffffff); m.emissive.set(0); }
  chosen = id; $('find').value = id || ''; const meets = $('meets'); meets.replaceChildren();
  if (id) {
    const b = bones[id], m = parts[id].material; m.color.set(0xff8a66); m.emissive.set(0x5c1c08);
    $('name').textContent = label(id); $('where').textContent = b.where;
    const s = document.createElement('span'); s.textContent = 'Meets'; meets.append(s);
    for (const n of b.meets) { const c = document.createElement('button'); c.textContent = label(n); c.onclick = () => choose(n); meets.append(c); }
    meets.scrollLeft = 0; if (mode === 'solid') setSkin('clear');
  } else { $('name').textContent = 'Tap a bone to identify it'; $('where').textContent = 'Drag to rotate, pinch to zoom, two fingers to move.'; }
  draw();
}
function setSkin(m) {
  mode = m; if (skin) { skin.visible = m === 'solid'; veil.visible = m === 'clear'; nails.visible = m === 'solid'; }
  document.querySelectorAll('[data-skin]').forEach(b => b.setAttribute('aria-pressed', b.dataset.skin === m)); draw();
}
document.querySelectorAll('[data-skin]').forEach(b => b.onclick = () => { if (b.dataset.skin === 'solid') choose(null); setSkin(b.dataset.skin); });
document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => { const q = HOME[b.dataset.view]; goTo(q, frameFor(q)); });
$('about-open').onclick = () => $('about').showModal();
const groups = {};
for (const [id, b] of Object.entries(bones)) {
  const g = groups[b.group] ||= Object.assign(document.createElement('optgroup'), { label: b.group });
  g.append(new Option(b.name, id)); if (!g.parentNode) $('find').append(g);
}
$('find').onchange = e => choose(e.target.value || null);

/* ---------- model ---------- */
function veilMaterial() {           // see-through skin: clear in the middle, denser at the outline
  const m = new THREE.MeshStandardMaterial({ color: 0xe0a88c, roughness: 0.7, transparent: true, depthWrite: false });
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>',
    'float rim = 1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition)));\ndiffuseColor.a = mix(0.13, 0.72, rim * rim);\n#include <opaque_fragment>'); };
  return m;
}
async function load() {
  status.textContent = 'Loading the hand…';
  const res = await fetch('models/hand.glb'); if (!res.ok) throw new Error('HTTP ' + res.status);
  const gltf = await new THREE.GLTFLoader().parseAsync(await res.arrayBuffer(), '');
  const meshes = []; gltf.scene.traverse(o => o.isMesh && meshes.push(o));
  for (const o of meshes) {
    const kind = o.userData.kind, id = gltf.parser.json.nodes[gltf.parser.associations.get(o).nodes].name;
    if (kind === 'bone') { o.material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62 }); o.userData.id = id; parts[id] = o; hand.add(o); }
    else if (kind === 'nail') { nails = o; o.material = new THREE.MeshStandardMaterial({ color: 0xe9c0ae, roughness: 0.35, side: THREE.DoubleSide }); hand.add(o); }
    else {
      skin = o; o.material = new THREE.MeshStandardMaterial({ color: 0xc98d70, roughness: 0.75, side: THREE.DoubleSide });
      veil = new THREE.Group();
      const depth = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ colorWrite: false })), film = new THREE.Mesh(o.geometry, veilMaterial());
      depth.renderOrder = 2; depth.material.transparent = true; film.renderOrder = 3; veil.add(depth, film); hand.add(o, veil);
    }
  }
  const a = skin.geometry.attributes.position;
  for (let i = 0; i < a.count; i += 25) hull.push(new THREE.Vector3().fromBufferAttribute(a, i));
  status.textContent = ''; setSkin(mode); resize(); Object.assign(view, frameFor(HOME.palm)); draw();
}
const start = () => load().catch(e => {
  console.error(e); status.textContent = 'The hand did not load. ';
  const b = document.createElement('button'); b.textContent = 'Try again'; b.className = 'link'; b.onclick = start; status.append(b);
});
canvas.addEventListener('webglcontextrestored', draw);
document.addEventListener('visibilitychange', () => { if (!document.hidden) draw(); });
start();
