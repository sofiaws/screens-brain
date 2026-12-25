// 3D atlas brain for the Activation view: fsaverage5 pial / inflated cortex labelled with Desikan-Killiany
// regions, plus aseg subcortical meshes (built by site/scripts/build_brain_mesh.py).
// Returns an element whose .value is the clicked region key (fires "input"), like the other views.
import {tone} from "./atlas.js";

const dec = (b64, T) => { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return new T(u.buffer); };

export function decodeMesh(j) {
  const faces = dec(j.faces, Uint16Array);
  const hemis = {};
  for (const h of ["lh", "rh"]) {
    const H = j.hemis[h];
    hemis[h] = {pial: Float32Array.from(dec(H.pial, Int16Array), v => v / 10), inflated: Float32Array.from(dec(H.inflated, Int16Array), v => v / 10), labels: dec(H.labels, Uint8Array)};
  }
  const deep = j.deep.map(d => ({region: d.region, hemi: d.hemi, verts: Float32Array.from(dec(d.verts, Int16Array), v => v / 10), faces: dec(d.faces, Uint16Array)}));
  return {regions: j.regions, faces, hemis, deep, names: new Set([...j.regions, ...deep.map(d => d.region)])};
}

const css = (n, fb) => getComputedStyle(document.documentElement).getPropertyValue(n).trim() || fb;
const HEMI = {lh: "L", rh: "R"};
const VIEWS = {"Left": [-1, 0, 0], "Right": [1, 0, 0], "Left medial": [1, 0, 0, "lh"], "Right medial": [-1, 0, 0, "rh"], "Top": [0, -0.08, 1], "Bottom": [0, 0.08, -1], "Front": [0, 1, 0.1], "Back": [0, -1, 0.1]};

export function brain3d(THREE, mesh, stats, {selected = null, height = 440, invalidation} = {}) {
  // stats: Map "region|L" / "region|R" -> {tested, pos, neg, null, mixed}
  const root = document.createElement("div");
  root.className = "sbr-3d";
  root.value = selected;
  const bar = document.createElement("div"); bar.className = "sbr-3d-bar";
  const wrap = document.createElement("div"); wrap.className = "sbr-3d-canvas"; wrap.style.height = height + "px";
  const tip = document.createElement("div"); tip.className = "sbr-3d-tip"; tip.hidden = true;
  wrap.append(tip); root.append(bar, wrap);

  const C = {pos: new THREE.Color(css("--sbr-pos", "#bf6a36")), neg: new THREE.Color(css("--sbr-neg", "#457392")), mixed: new THREE.Color(css("--sbr-mixed", "#7f6189")),
             null: new THREE.Color(css("--sbr-null", "#a8b0ba")), base: new THREE.Color(css("--sbr-brain", "#e3e6ea")), wall: new THREE.Color(css("--sbr-brain-wall", "#c9ced5")),
             sel: new THREE.Color(css("--sbr-ink", "#16202a"))};
  const colorFor = key => {
    const s = stats.get(key);
    if (!s || !s.tested) return C.base;
    const t = tone(s);
    return C.base.clone().lerp(C[t.cls] || C.null, t.cls === "null" ? 0.75 : 0.35 + 0.65 * t.op);
  };

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(28, 1, 1, 3000);
  camera.up.set(0, 0, 1);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.1));
  const sun = new THREE.DirectionalLight(0xffffff, 1.4); camera.add(sun); sun.position.set(0.3, 0.6, 1); scene.add(camera);
  const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  wrap.append(renderer.domElement);

  let surface = "pial", deepOn = false, hideHemi = null;
  const cortex = {};
  for (const h of ["lh", "rh"]) {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(mesh.hemis[h].pial.slice(), 3));
    g.setIndex(new THREE.BufferAttribute(mesh.faces, 1));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(mesh.hemis[h].labels.length * 3), 3));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({vertexColors: true, transparent: true, opacity: 1}));
    m.userData = {hemi: h};
    cortex[h] = m; scene.add(m);
  }
  const deep = mesh.deep.map(d => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(d.verts, 3)); g.setIndex(new THREE.BufferAttribute(d.faces, 1)); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({color: 0xffffff}));
    m.userData = {region: d.region, hemi: d.hemi}; m.visible = false; scene.add(m);
    return m;
  });
  const keyOf = (region, hemi) => region + "|" + (HEMI[hemi] || "L");

  function paint() {
    for (const h of ["lh", "rh"]) {
      const lab = mesh.hemis[h].labels, col = cortex[h].geometry.attributes.color;
      const cache = new Map();
      for (let v = 0; v < lab.length; v++) {
        let c;
        if (lab[v] === 255) c = C.wall;
        else {
          const r = mesh.regions[lab[v]];
          c = cache.get(r) || (cache.set(r, root.value === r ? colorFor(keyOf(r, h)).clone().lerp(C.sel, 0.45) : colorFor(keyOf(r, h))), cache.get(r));
        }
        col.setXYZ(v, c.r, c.g, c.b);
      }
      col.needsUpdate = true;
      cortex[h].material.opacity = deepOn ? 0.16 : 1;
      cortex[h].material.transparent = deepOn;  // opaque otherwise, so the far hemisphere never shows through
      cortex[h].material.needsUpdate = true;
      cortex[h].material.depthWrite = !deepOn;
      cortex[h].visible = hideHemi !== h;
    }
    for (const m of deep) {
      const {region, hemi} = m.userData;
      const k = hemi ? keyOf(region, hemi) : region + "|L";
      const c = colorFor(k).clone();
      m.material.color.copy(root.value === region ? c.lerp(C.sel, 0.45) : c);
      m.visible = deepOn && hideHemi !== hemi;
    }
    draw();
  }

  // camera orbit around the brain centre (up = superior)
  const target = new THREE.Vector3(0, -18, 12);
  let dist = 340, az = Math.PI, el = 0.15;
  function place() {
    camera.position.set(target.x + dist * Math.cos(el) * Math.cos(az), target.y + dist * Math.cos(el) * Math.sin(az), target.z + dist * Math.sin(el));
    camera.lookAt(target);
  }
  function setView(name) {
    const [x, y, z, hide] = VIEWS[name];
    az = Math.atan2(y, x); el = Math.asin(z / Math.hypot(x, y, z)); hideHemi = hide || null;
    place(); paint();
  }
  let raf = 0;
  const draw = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; renderer.render(scene, camera); }); };
  function resize() {
    const w = wrap.clientWidth || 600;
    renderer.setSize(w, height, false); renderer.domElement.style.width = "100%"; renderer.domElement.style.height = height + "px";
    camera.aspect = w / height; camera.updateProjectionMatrix(); draw();
  }

  // pointer: drag rotates, click selects, hover shows tooltip
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  let down = null, moved = false;
  function pick(ev) {
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const targets = deepOn ? deep.filter(m => m.visible) : Object.values(cortex).filter(m => m.visible);
    const hit = ray.intersectObjects(targets, false)[0];
    if (!hit) return null;
    if (hit.object.userData.region) return {region: hit.object.userData.region, hemi: hit.object.userData.hemi || ""};
    const h = hit.object.userData.hemi, l = mesh.hemis[h].labels[hit.face.a];
    return l === 255 ? null : {region: mesh.regions[l], hemi: h};
  }
  const el2 = renderer.domElement;
  el2.addEventListener("pointerdown", ev => { down = {x: ev.clientX, y: ev.clientY, az, el}; moved = false; el2.setPointerCapture(ev.pointerId); });
  el2.addEventListener("pointermove", ev => {
    if (down) {
      const dx = ev.clientX - down.x, dy = ev.clientY - down.y;
      if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
      az = down.az - dx * 0.008; el = Math.max(-1.5, Math.min(1.5, down.el + dy * 0.008)); place(); draw(); tip.hidden = true; return;
    }
    const p = pick(ev);
    if (!p) { tip.hidden = true; el2.style.cursor = "grab"; return; }
    const s = stats.get(keyOf(p.region, p.hemi)) || {tested: 0};
    const name = p.region.charAt(0).toUpperCase() + p.region.slice(1);
    tip.innerHTML = `<b>${name}</b>${p.hemi ? " (" + HEMI[p.hemi] + ")" : ""}<br>${s.tested ? `${s.tested} ${s.unit || "test"}${s.tested === 1 ? "" : "s"}: ${s.pos} higher, ${s.neg} lower${s.mixed ? `, ${s.mixed} direction not reported` : ""}, ${s.null} no association` : "not tested"}`;
    const r = wrap.getBoundingClientRect();
    tip.style.left = Math.min(ev.clientX - r.left + 12, r.width - 220) + "px"; tip.style.top = (ev.clientY - r.top + 12) + "px"; tip.hidden = false;
    el2.style.cursor = s.tested ? "pointer" : "grab";
  });
  el2.addEventListener("pointerup", ev => {
    const wasDrag = moved; down = null;
    if (wasDrag) return;
    const p = pick(ev);
    if (p && (stats.get(keyOf(p.region, p.hemi)) || {}).tested) { root.value = p.region; paint(); root.dispatchEvent(new Event("input", {bubbles: true})); }
  });
  el2.addEventListener("pointerleave", () => { tip.hidden = true; });
  el2.addEventListener("wheel", ev => { ev.preventDefault(); dist = Math.max(160, Math.min(900, dist * (1 + Math.sign(ev.deltaY) * 0.08))); place(); draw(); }, {passive: false});

  // toolbar
  const btn = (label, fn, cls = "") => { const b = document.createElement("button"); b.type = "button"; b.className = "sbr-chip " + cls; b.textContent = label; b.onclick = () => fn(b); bar.append(b); return b; };
  for (const v of Object.keys(VIEWS)) btn(v, () => setView(v));
  const sep = document.createElement("span"); sep.className = "sbr-3d-sep"; bar.append(sep);
  btn("Deep structures", b => { deepOn = !deepOn; b.classList.toggle("on", deepOn); paint(); }, "toggle");
  btn("Inflated", b => {
    surface = surface === "pial" ? "inflated" : "pial"; b.classList.toggle("on", surface === "inflated");
    for (const h of ["lh", "rh"]) { cortex[h].geometry.attributes.position.array.set(mesh.hemis[h][surface]); cortex[h].geometry.attributes.position.needsUpdate = true; cortex[h].geometry.computeVertexNormals(); cortex[h].geometry.computeBoundingSphere(); }
    draw();
  }, "toggle");

  const ro = new ResizeObserver(resize); ro.observe(wrap);
  setView("Left");
  requestAnimationFrame(resize);
  const dispose = () => { ro.disconnect(); renderer.dispose(); renderer.forceContextLoss?.(); };
  if (invalidation) invalidation.then(dispose);
  return root;
}
