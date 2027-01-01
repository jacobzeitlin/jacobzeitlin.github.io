import * as THREE from './vendor/three.min.js';
import { structures, layers, label } from './structures.js';
import { regions, views, nerveLinks, musclesOf, territory } from './views.js';

const $ = id => document.getElementById(id), canvas = $('stage'), status = $('status');
const el = (tag, props, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); }
catch (e) { status.textContent = 'This browser could not start 3D graphics. Try updating iOS or closing other tabs.'; throw e; }
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(28, 1, 0.05, 60), hand = new THREE.Group();
scene.add(hand, new THREE.HemisphereLight(0xeaf6ff, 0xa98672, 1.7));
const light = (hex, power, ...at) => { const l = new THREE.DirectionalLight(hex, power); l.position.set(...at); scene.add(l); };
light(0xfff3e0, 2.6, -3, 4, 5); light(0xcfe6e6, 1.0, 3, -2, 5); light(0xffffff, 1.2, 1, 3, -5);

/* ---------- camera: the hand turns about `pivot`, a point in the model that sits at view.x, view.y ---------- */
const TILT = THREE.MathUtils.degToRad(4), TAN = Math.tan(THREE.MathUtils.degToRad(14));     // the forearm leans a little in the data
const facing = deg => new THREE.Quaternion().setFromEuler(new THREE.Euler(0, THREE.MathUtils.degToRad(deg), 0)).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), TILT));
const HOME = { palm: facing(0), back: facing(180) };
const view = { dist: 8, x: 0, y: 0 }, spin = { x: 0, y: 0 }, pivot = new THREE.Vector3(), tmp = new THREE.Vector3();
let fit = 8, glide = null, last = 0, queued = false;
const draw = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };        // only when something changes
const place = () => { hand.position.copy(pivot).applyQuaternion(hand.quaternion).negate(); hand.position.x += view.x; hand.position.y += view.y; };
function repivot(p) {                                             // turn about another point from now on, without moving the picture
  place(); tmp.copy(p).applyQuaternion(hand.quaternion).add(hand.position);
  pivot.copy(p); view.x = tmp.x; view.y = tmp.y; view.dist -= tmp.z;
}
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
  camera.position.set(0, 0, view.dist); place();
  renderer.render(scene, camera);
}
function goTo(q, v) {
  spin.x = spin.y = 0; under = null;
  if (calm.matches) { hand.quaternion.copy(q); Object.assign(view, v); glide = null; }
  else glide = { t: 0, q0: hand.quaternion.clone(), q1: q.clone(), v0: { ...view }, v1: v };
  last = performance.now(); draw();
}
const lookFrom = q => { repivot(aim.center); goTo(q, frameFor(q)); };

/* ---------- framing: how far back, and where, to show the whole hand, or the part in `aim`, from a given side ---------- */
const whole = { hull: [], center: new THREE.Vector3() };         // sampled surface points, and the point to turn about
let aim = whole, room = { w: 1, h: 1 };                          // free pixels between the panels
function frameFor(q, { hull, center } = aim) {
  const pts = hull.map(p => p.clone().sub(center).applyQuaternion(q)), f = stage.h / (2 * TAN), out = { dist: 9, x: 0, y: 0 };
  if (!pts.length) return out;
  for (let i = 0; i < 8; i++) {
    let l = 1e9, r = -1e9, b = 1e9, t = -1e9;
    for (const p of pts) { const k = f / (out.dist - p.z), x = (p.x + out.x) * k, y = (p.y + out.y) * k; l = Math.min(l, x); r = Math.max(r, x); b = Math.min(b, y); t = Math.max(t, y); }
    out.x -= (l + r) / 2 * out.dist / f; out.y -= (b + t) / 2 * out.dist / f;
    out.dist *= Math.max((r - l) / (room.w * 0.9), (t - b) / (room.h * 0.96));
  }
  return out;
}

/* ---------- layout: keep the hand centered between header, footer and layer buttons ---------- */
let stage = { w: 1, h: 1 }, base = 0, span = 8;                  // span: how far back shows all of `aim`
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
  const foot = $('bottom').getBoundingClientRect(), rail = $('layers'), side = foot.width < w * 0.7;
  if (!chosen) base = foot.height;            // choosing a structure makes the panel a little taller; let it cover the forearm rather than resize the hand
  rail.classList.toggle('two', rail.children.length * 44 + 8 > (side ? h - 16 : h - base - $('top').getBoundingClientRect().bottom - 76));      // two columns where one would not fit above the panel at its tallest
  const edge = rail.getBoundingClientRect().left, box = side ? { l: foot.right, t: 0, r: edge, b: h } : { l: 0, t: $('top').getBoundingClientRect().bottom - 10, r: edge + 4, b: $('details').hidden ? h - base : foot.top };
  const bw = Math.max(80, box.r - box.l), bh = Math.max(80, box.b - box.t), old = span;
  const half = rail.offsetHeight / 2, low = $('details').hidden ? foot.top - 6 - half : Infinity;
  rail.style.top = Math.max(half + 8, side ? h / 2 : Math.max(Math.min((box.t + box.b) / 2, low), box.t + half)) + 'px';
  rail.style.visibility = !side && !$('details').hidden && rail.getBoundingClientRect().bottom > foot.top + 6 ? 'hidden' : '';       // open details need the room on a short screen
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.setViewOffset(w, h, w / 2 - (box.l + box.r) / 2, h / 2 - (box.t + box.b) / 2, w, h);
  stage = { w, h };
  room = { w: bw, h: bh }; span = frameFor(scope ? scope.q : HOME.palm).dist; fit = scope ? frameFor(HOME.palm, whole).dist : span;
  if (glide) glide.v1.dist *= span / old;
  view.dist *= span / old; draw();
}
new ResizeObserver(resize).observe(canvas); new ResizeObserver(resize).observe($('bottom'));

/* ---------- touch: one finger turns, two fingers zoom, move and twist ---------- */
const fingers = new Map(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), dq = new THREE.Quaternion();
const spinAbout = (axis, a) => hand.quaternion.premultiply(dq.setFromAxisAngle(axis, a)).normalize();
const turn = (dx, dy) => { under = null; spinAbout(Y, dx * 0.0085); spinAbout(X, dy * 0.0085); };
const unitsPerPx = () => 2 * view.dist * TAN / stage.h;
const zoom = k => { under = null; view.dist = Math.min(fit * 1.6, Math.max(0.55, view.dist / k)); };
const pair = () => { const [a, b] = [...fingers.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.hypot(a.x - b.x, a.y - b.y) || 1, a: Math.atan2(b.y - a.y, b.x - a.x) }; };
function zoomAt(k, cx, cy) {        // zoom around a point on screen
  const v = camera.view, u = unitsPerPx(), px = (cx - stage.w / 2 + v.offsetX) * u, py = -(cy - stage.h / 2 + v.offsetY) * u, d = view.dist;
  zoom(k); const s = view.dist / d; view.x = px * s - (px - view.x); view.y = py * s - (py - view.y); limit();
}
function limit() {                  // the middle of the hand cannot leave the screen by much
  place(); const dx = Math.max(-1.4, Math.min(1.4, hand.position.x)) - hand.position.x, dy = Math.max(-1.7, Math.min(1.7, hand.position.y)) - hand.position.y; view.x += dx; view.y += dy;
}
function centerPivot() {            // zoomed in: turn about what is in the middle of the screen
  if (view.dist > span * 0.7) return repivot(aim.center);
  const hit = cast(stage.w / 2 - camera.view.offsetX, stage.h / 2 - camera.view.offsetY)[0];
  if (hit) repivot(hand.worldToLocal(hit.point.clone()));
}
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
  if (tap && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) > 8) { tap = null; if (fingers.size === 1) centerPivot(); }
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

/* ---------- what is shown ---------- */
const CLEAR = { vertexColors: true, roughness: 0.5, transparent: true, opacity: 0.5, depthWrite: false };     // spaces and zones: films in their own colors
const LOOK = {                       // color of the layer dot, and how the material looks
  skin: { css: '#d39a7c' }, landmark: { css: '#8fcf78', vertexColors: true, roughness: 0.8 }, nail: { css: '#f3cfc2', vertexColors: true, roughness: 0.4 },
  nerve: { css: '#f2c521', color: 0xf0bd12, roughness: 0.5 }, artery: { css: '#e0403a', color: 0xcf2420, roughness: 0.42 }, vein: { css: '#5478e6', color: 0x3558c4, roughness: 0.45 },
  muscle: { css: '#b9473c', vertexColors: true, roughness: 0.66 }, tendon: { css: '#f1ebdb', color: 0xd9d3c1, roughness: 0.46 },
  sheath: { css: '#94afe6', color: 0x92aee2, roughness: 0.5 }, fascia: { css: '#b9c4cc', color: 0xa9b6c0, roughness: 0.55 }, ligament: { css: '#7cc9ae', color: 0x84c4ac, roughness: 0.6 }, capsule: { css: '#cf9ac8', color: 0xbf86b8, roughness: 0.6 },
  bone: { css: '#dcbd85', vertexColors: true, roughness: 0.62 },
  space: { css: '#4fbcbc', ...CLEAR }, zone: { css: '#9d8ee0', ...CLEAR },
};
const parts = {}, ghost = new THREE.Mesh(), hidden = new Set(), shown = Object.fromEntries(layers.map(([k]) => [k, !['landmark', 'vein', 'capsule', 'space', 'zone'].includes(k)]));     // the rest start on
const filmy = id => /^(syn_|ub$|rb$|c\ds$|fcrs$|sp_|zn_)/.test(id);      // synovial sheaths, spaces and zones are see-through, so what they hold shows inside
const hot = new THREE.MeshStandardMaterial({ color: 0xff8a5c, emissive: 0x6a2008, roughness: 0.55 }), glow = new THREE.MeshStandardMaterial({ color: 0xff8a5c, emissive: 0x6a2008, roughness: 0.55, transparent: true, opacity: 0.6, depthWrite: false });
let chosen = null, solo = false, skin, veil, skinMode = 'clear', under = null;
let scope = null, before = null;                                 // the region or ready-made view on screen; what was shown before a ready-made view changed it
const within = (id, L) => !scope || scope.all.has(id) || !!scope.set && !scope.layers.has(L);      // a layer that a view does not use can still be turned on, whole
function refresh() {
  for (const [id, o] of Object.entries(parts)) {
    const L = o.userData.layer;
    o.visible = id === chosen || within(id, L) && (solo ? L === 'bone' || L === 'tendon' && structures[chosen].layer === 'zone' : (shown[L] || skinMode === 'solid' && /^nail_plate/.test(id)) && !hidden.has(id));     // skin alone still has its nails
    const clear = CLEAR === o.userData.clear; o.material = id !== chosen ? o.userData.look : clear ? glow : hot; o.renderOrder = filmy(id) && (clear || id !== chosen) ? 1 : 0;
  }
  ghost.visible = !!chosen; if (chosen) ghost.geometry = parts[chosen].geometry;
  const bare = solo && structures[chosen].layer !== 'landmark';      // a landmark makes no sense without the skin
  if (skin) { skin.visible = skinMode === 'solid' && !bare; veil.visible = skinMode === 'clear' && !bare; }
  const on = k => k === 'skin' ? { solid: true, clear: 'half', none: false }[skinMode] : shown[k];
  for (const b of document.querySelectorAll('#layers [data-layer]')) {
    const k = b.dataset.layer; b.dataset.on = on(k);
    if (k === 'skin') b.setAttribute('aria-label', 'Skin: ' + { solid: 'solid', clear: 'see-through', none: 'off' }[skinMode]); else b.setAttribute('aria-pressed', on(k));
  }
  for (const b of document.querySelectorAll('#layers [data-group]')) {
    const ks = b.dataset.group.split(' '); b.dataset.on = ks.some(on);
    b.firstChild.querySelectorAll('i').forEach((d, i) => d.dataset.on = on(ks[i]));
    b.setAttribute('aria-label', b.textContent + ': ' + ks.map(k => LAYER[k].toLowerCase() + ' ' + { true: 'on', half: 'see-through', false: 'off' }[on(k)]).join(', '));
  }
  if (!chosen) $('where').textContent = idle();
  const n = hidden.size; $('restore').hidden = !n || solo; $('restore').textContent = n === 1 ? 'Bring back 1 hidden' : `Bring back ${n} hidden`;
  $('only').setAttribute('aria-pressed', solo); draw();
}
/* layer buttons: a group with one layer turns it on and off, the others open to their parts */
const LAYER = Object.fromEntries([['skin', 'Skin'], ...layers]), GROUPS = [['Skin', 'skin landmark nail'], ['Nerves', 'nerve'], ['Vessels', 'artery vein'], ['Muscles', 'muscle'], ['Tendons', 'tendon sheath zone'], ['Fascia', 'fascia space'], ['Joints', 'ligament capsule'], ['Bones', 'bone']];
const dot = k => { const i = el('i'); i.style.setProperty('--c', LOOK[k].css); return i; };
const layerButton = k => { const b = el('button', { onclick: () => toggle(k) }, dot(k), LAYER[k]); b.dataset.layer = k; return b; };
for (const [name, keys] of GROUPS) {
  const ks = keys.split(' '); if (ks.length === 1) { $('layers').append(layerButton(ks[0])); continue; }
  const b = el('button', { onclick: () => unfold(b) }, el('span', { className: 'dots' }, ...ks.map(dot)), name), box = el('div', { className: 'parts', hidden: true }, ...ks.map(layerButton));
  b.dataset.group = keys; b.setAttribute('aria-expanded', false); box.setAttribute('role', 'group'); box.setAttribute('aria-label', name);
  $('layers').append(el('div', {}, b, box));
}
function unfold(b) {                // open the parts of one group, or close them all
  for (const g of document.querySelectorAll('#layers [data-group]')) {
    const open = g === b && g.nextSibling.hidden; g.nextSibling.hidden = !open; g.setAttribute('aria-expanded', open);
    if (open) g.nextSibling.style.top = g.parentNode.offsetTop + g.offsetHeight / 2 + 'px';
  }
}
document.addEventListener('pointerdown', e => { if (!$('layers').contains(e.target)) unfold(); });
$('layers').onkeydown = e => { const b = document.querySelector('#layers [aria-expanded=true]'); if (e.key === 'Escape' && b) { unfold(); b.focus(); } };
function toggle(k) {
  under = null;
  if (solo) solo = false;            // leaving "Only this": show the layers again as they were
  else if (k === 'skin') skinMode = { clear: 'none', none: 'solid', solid: 'clear' }[skinMode];
  else shown[k] = !shown[k];
  if (k === 'skin' ? skinMode === 'solid' : chosen && structures[chosen].layer === k && !shown[k]) return choose(null);
  refresh();
}
$('restore').onclick = () => { hidden.clear(); under = null; refresh(); };

/* ---------- choosing a structure ---------- */
const ray = new THREE.Raycaster(), at = new THREE.Vector2();
function cast(x, y, only = () => true) {
  place(); hand.updateMatrixWorld(true); at.set(x / stage.w * 2 - 1, 1 - y / stage.h * 2); ray.setFromCamera(at, camera);
  return ray.intersectObjects(Object.values(parts).filter(o => o.visible && only(o)), false);
}
const THIN = { landmark: 9, nerve: 3, artery: 3, vein: 3 };        // narrow things count as hit from this many pixels away
function beside(cx, cy, depth) {
  for (const r of [3, 5, 9]) for (let i = 0; i < 8; i++) {
    const x = cx + r * Math.cos(i * Math.PI / 4), y = cy + r * Math.sin(i * Math.PI / 4), h = cast(x, y, o => THIN[o.userData.layer] >= r)[0];
    if (h && h.distance < depth + 0.12 && cast(x, y)[0].object === h.object) return h.object.userData.id;      // only if nothing covers it there
  }
}
function pick(cx, cy) {
  if (under && chosen && Math.hypot(cx - under.x, cy - under.y) < 16) {       // same spot again: the next structure underneath
    under.i = (under.i + 1) % under.ids.length; return choose(under.ids[under.i], false, true);
  }
  for (const r of [0, 7, 14]) for (let i = 0; i < (r ? 8 : 1); i++) {     // a fingertip is wide: look nearby too
    const hits = cast(cx + r * Math.cos(i * Math.PI / 4), cy + r * Math.sin(i * Math.PI / 4)), ids = [...new Set(hits.map(h => h.object.userData.id))];
    if (ids.length) {
      const wall = skinMode === 'solid' && ray.intersectObject(skin, false)[0], inside = !!wall && wall.distance < hits[0].distance;
      const near = !r && !THIN[structures[ids[0]].layer] && beside(cx, cy, hits[0].distance); if (near) ids.splice(0, ids.length, ...new Set([near, ...ids]));
      choose(ids[0], false, false, near ? undefined : inside); under = { x: cx, y: cy, ids, i: 0 }; return;
    }
  }
  choose(null);
}
const OUTSIDE = /^(cr|ln|pt|ar|nail_(plate|epo|fold|lat|lunula))_/;       // seen on the surface: solid skin can stay
function choose(id, go = false, keep = false, inside = !OUTSIDE.test(id)) {
  if (!keep) under = null;
  chosen = id; $('acts').hidden = !id; if (!id) { solo = false; details(false); }
  if (id) {
    const s = structures[id], o = parts[id]; hidden.delete(id); if (within(id, s.layer)) shown[s.layer] = true; if (skinMode === 'solid' && inside) skinMode = 'clear';
    $('name').textContent = label(id); $('where').textContent = s.line;
    $('facts').replaceChildren(...s.facts.flatMap(([k, v]) => [el('dt', { textContent: k }), el('dd', {}, ...(k === 'Nerve' ? nerveLinks(v).map(([t, n]) => n ? el('button', { textContent: t, className: 'link', onclick: () => choose(n, true) }) : t) : [v]))]));
    const own = musclesOf(id);
    $('moves').replaceChildren(...(own.length ? [el('h3', { textContent: 'Muscles it supplies' }), ...(own.length > 2 ? [el('button', { textContent: 'Show them together', className: 'go', onclick: () => enter(views.find(v => v.key === id) || { ...territory(id), set: true }) })] : []), ...own.map(chip)] : []));
    $('see').replaceChildren(...(own.length ? [el('h3', { textContent: 'Related' })] : []), ...s.see.filter(n => !own.includes(n)).map(chip));
    $('details').scrollTop = 0;
    if (go) focus(o);
  } else $('name').textContent = 'Tap a structure to identify it';
  refresh();
}
const chip = n => el('button', { textContent: label(n), onclick: () => choose(n, true) });
function idle() {                    // the line under "Tap a structure"
  if (!scope) return 'Drag to rotate, pinch to zoom. Tap the same spot again for what lies underneath.';
  const off = scope.set ? [] : layers.filter(([k]) => scope.layers.has(k) && !shown[k]).map(l => l[1].toLowerCase());
  return scope.line + (off.length ? ` Turned off: ${off.join(', ').replace(/, ([^,]*)$/, ' and $1')}.` : '');
}
function details(open) { $('details').hidden = !open; $('more').setAttribute('aria-expanded', open); }
$('more').onclick = () => details($('details').hidden);
$('hide').onclick = () => { hidden.add(chosen); choose(null); };
$('only').onclick = () => { solo = !solo; under = null; refresh(); };
function focus(o) {                  // bring a structure to the middle of the screen, from the side that shows it best
  const s = o.geometry.boundingSphere, c = hand.worldToLocal(o.localToWorld(s.center.clone())), r = s.radius * o.parent.scale.x, best = facing(o.userData.view || 0);
  repivot(c);
  const size = Math.max(r * 1.3, 0.24), near = hand.quaternion.angleTo(best) < 0.9;
  goTo(near ? hand.quaternion : best, { x: 0, y: 0, dist: Math.min(fit, size / TAN * stage.h / Math.min(room.w, room.h)) });
}
document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => lookFrom(HOME[b.dataset.view]));

/* ---------- regions and ready-made views: show one part of the hand. A region only narrows what is shown; a view also picks the layers ---------- */
const restore = () => { if (before) { Object.assign(shown, before.shown); skinMode = before.skinMode; hidden.clear(); before.hidden.forEach(id => hidden.add(id)); before = null; } };
function aimAt(frame) {
  if (!frame) return whole;
  const hull = [], low = new THREE.Vector3(9, 9, 9), high = new THREE.Vector3(-9, -9, -9);
  for (const id of frame) {
    const o = parts[id], a = o.geometry.attributes.position, step = Math.max(1, a.count >> 7);
    for (let i = 0; i < a.count; i += step) { const p = new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(o.matrix).applyMatrix4(o.parent.matrix); hull.push(p); low.min(p); high.max(p); }
  }
  return { hull, center: low.add(high).multiplyScalar(0.5) };
}
function enter(v) {
  if (!skin) return;                 // not loaded yet
  const was = before; if (!v.set) restore(); else if (!was) before = { shown: { ...shown }, skinMode, hidden: [...hidden] };
  const q = facing(v.turn || 0); if (v.tilt) q.premultiply(new THREE.Quaternion().setFromAxisAngle(X, THREE.MathUtils.degToRad(v.tilt)));
  scope = { ...v, q, all: new Set(v.ids), layers: new Set(v.ids.map(id => structures[id].layer)) };
  if (v.set) { for (const k in shown) shown[k] = scope.layers.has(k); hidden.clear(); skinMode = v.skin || 'clear'; } else if (skinMode === 'solid') skinMode = 'clear';
  aim = aimAt(v.frame); header(); choose(null); resize(); lookFrom(q);
  if (v.pick) choose(v.pick);          // a nerve stays highlighted, through the muscles that cover it
}
function leave(go = true) {          // back to the whole hand
  restore(); scope = null; aim = whole; header(); choose(null); resize();
  if (go) lookFrom(hand.quaternion.angleTo(HOME.palm) < hand.quaternion.angleTo(HOME.back) ? HOME.palm : HOME.back);
}
function header() { $('title').textContent = scope ? scope.title : 'Right hand'; $('leave').hidden = !scope; $('about-open').hidden = !!scope; }
$('leave').onclick = () => leave();
const shutViews = e => { $('views').close(); if (e.detail) document.activeElement?.blur(); };
const go = v => e => { shutViews(e); enter(v); };
$('regions').append(...regions.map(v => el('button', { textContent: v.title, onclick: go(v) })));
$('ready').append(...views.map(v => el('button', { onclick: go(v) }, v.title, el('small', { textContent: v.line }))));
$('views-open').onclick = () => $('views').showModal();
$('views-close').onclick = shutViews;

/* ---------- list of structures ---------- */
const shut = e => { $('finder').close(); if (e.detail) document.activeElement?.blur(); };         // after a tap, leave no focus ring on the button that opened the list
const plain = s => s.toLowerCase().replace(/[^a-z0-9]+/g, ' '), entries = Object.entries(structures);
const words = Object.fromEntries(entries.map(([id, s]) => [id, ' ' + plain(label(id) + ' ' + s.also) + ' '])), wider = Object.fromEntries(entries.map(([id, s]) => [id, words[id] + plain(s.group + ' ' + layers.find(l => l[0] === s.layer)[1]) + ' ']));
const row = (id, note, name = label(id)) => el('button', { onclick: e => { shut(e); if (scope && !scope.all.has(id)) leave(false); choose(id, true); } }, name, ...(note ? [el('small', { textContent: note })] : []));
function fill() {
  const q = plain($('q').value).trim().split(' ').filter(Boolean), list = $('list'); list.scrollTop = 0;
  if (q.length) {
    const score = id => { const t = plain(structures[id].name); return (t.startsWith(q[0]) ? 0 : 1) + (words[id].includes(' ' + q.join(' ') + ' ') ? 0 : 1); };
    const find = W => entries.map(([id]) => id).filter(id => q.every(w => W[id].includes(' ' + w))).sort((a, b) => score(a) - score(b)), hits = [...new Set([...find(words), ...find(wider)])];     // by name, then by group
    return list.replaceChildren(...(hits.length ? hits.map(id => row(id, structures[id].group)) : [el('p', { id: 'none', textContent: 'No structure matches that. Try part of the name.' })]));
  }
  if (byRegion) return list.replaceChildren(...regions.map(v => {
    const box = el('details', { open: scope?.key === v.key }, el('summary', { textContent: v.title }));
    const open = () => {              // filled when first opened: region, then layer, then structures
      if (!box.open || box.children.length > 1) return;
      const own = id => structures[id].finger.split(' ')[0] === v.key ? structures[id].name : label(id);      // inside a finger, its name goes without saying
      box.append(el('button', { textContent: 'Show on the hand', className: 'go', onclick: e => { shut(e); enter(v); } }), ...layers.flatMap(([k, name]) => {
        const ids = entries.filter(([id, s]) => s.layer === k && v.ids.includes(id)).map(e => e[0]); if (!ids.length) return [];
        return [el('details', {}, el('summary', {}, el('span', {}, dot(k), name), el('small', { textContent: ids.length })), ...ids.map(id => row(id, '', own(id))))];
      }));
    };
    box.addEventListener('toggle', open); open(); return box;
  }));
  list.replaceChildren(...layers.flatMap(([k, name]) => {
    const h = el('h3', {}, el('i'), name); h.style.setProperty('--c', LOOK[k].css);
    const groups = Map.groupBy ? Map.groupBy(entries.filter(e => e[1].layer === k), e => e[1].group) : entries.filter(e => e[1].layer === k).reduce((m, e) => m.set(e[1].group, [...(m.get(e[1].group) || []), e]), new Map());
    return [h, ...[...groups].map(([g, es]) => el('details', {}, el('summary', { textContent: g }), ...es.map(([id]) => row(id))))];
  }));
}
let byRegion = false;
const by = region => { byRegion = region; for (const b of document.querySelectorAll('[data-by]')) b.setAttribute('aria-pressed', (b.dataset.by === 'region') === region); fill(); };
document.querySelectorAll('[data-by]').forEach(b => b.onclick = () => by(b.dataset.by === 'region'));      // hidden while searching
$('find-open').onclick = () => { $('q').value = ''; by(scope && !scope.set || byRegion); $('finder').showModal(); $('list').querySelector('details[open]')?.scrollIntoView(); };
$('find-close').onclick = shut;
$('q').oninput = fill;
$('q').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); $('q').blur(); } };
if (window.visualViewport) visualViewport.addEventListener('resize', () => document.documentElement.style.setProperty('--vh', visualViewport.height + 'px'));
$('about-open').onclick = () => $('about').showModal();
document.querySelectorAll('#about a').forEach(a => { a.target = '_blank'; a.rel = 'noopener'; });

/* ---------- model ---------- */
function veilMaterial() {           // see-through skin: clear in the middle, denser at the outline
  const m = new THREE.MeshStandardMaterial({ color: 0xe0a88c, roughness: 0.7, transparent: true, depthWrite: false });
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>',
    'float rim = 1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition)));\ndiffuseColor.a = mix(0.10, 0.62, rim * rim);\n#include <opaque_fragment>'); };
  return m;
}
async function load() {
  status.textContent = 'Loading the hand…';
  const res = await fetch('models/hand.glb'); if (!res.ok) throw new Error('HTTP ' + res.status);
  const gltf = await new THREE.GLTFLoader().parseAsync(await res.arrayBuffer(), '');
  const root = gltf.scene.children[0], look = {}, film = new THREE.MeshStandardMaterial({ color: 0x6fb0ea, roughness: 0.3, transparent: true, opacity: 0.38, depthWrite: false });
  for (const k in LOOK) { const { css, ...m } = LOOK[k]; look[k] = new THREE.MeshStandardMaterial(m); }
  look.hood = new THREE.MeshStandardMaterial({ color: 0xb9b4a4, roughness: 0.5 });       // extensor mechanism: a shade darker than the tendons it joins
  hand.add(root); root.updateMatrix();
  for (const o of [...root.children]) {
    const id = gltf.parser.json.nodes[gltf.parser.associations.get(o).nodes].name, L = o.userData.layer; o.geometry.computeBoundingSphere();
    if (L === 'skin') {
      skin = o; o.material = new THREE.MeshStandardMaterial({ color: 0xc98d70, roughness: 0.75, side: THREE.DoubleSide });
      veil = new THREE.Group();
      const depth = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ colorWrite: false })), haze = new THREE.Mesh(o.geometry, veilMaterial());
      depth.renderOrder = 2; depth.material.transparent = true; haze.renderOrder = 3; veil.add(depth, haze);
    } else { o.userData.id = id; o.userData.clear = (L === 'space' || L === 'zone') && CLEAR; o.userData.look = o.userData.clear ? look[L] : filmy(id) ? film : /^(hood|[ru]sb|junct)_/.test(id) ? look.hood : look[L]; parts[id] = o; }
  }
  root.add(veil, ghost); ghost.renderOrder = 4; ghost.frustumCulled = false;      // the chosen structure also shows faintly through whatever covers it
  ghost.material = new THREE.MeshBasicMaterial({ color: 0xff8a5c, transparent: true, opacity: 0.42, depthTest: false, depthWrite: false });
  const a = skin.geometry.attributes.position; whole.hull.length = 0;
  for (let i = 0; i < a.count; i += 25) whole.hull.push(new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(root.matrix));
  status.textContent = ''; hand.quaternion.copy(HOME.palm); choose(null); resize(); Object.assign(view, frameFor(HOME.palm)); draw();
}
const start = () => load().catch(e => {
  console.error(e); status.replaceChildren('The hand did not load. ', el('button', { textContent: 'Try again', className: 'link', onclick: start }));
});
choose(null);
canvas.addEventListener('webglcontextrestored', draw);
document.addEventListener('visibilitychange', () => { if (!document.hidden) draw(); });
start();
