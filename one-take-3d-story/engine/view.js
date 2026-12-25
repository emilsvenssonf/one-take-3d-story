// Draws PROJECT/scene/scene.json with three.js and posts every frame back to scripts/render.py as a PNG.
// One picture is the average of many quick ones. Each has its own moment while the shutter is open (motion blur), its own point on the lens (depth of
// field), its own place on every lamp (soft shadows) and its own shift inside the pixel (smooth edges).
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {EXRLoader} from 'three/addons/loaders/EXRLoader.js';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {Font} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';

const SPOTS = 3, POINTS = 8, seed = {value: 0}, dice = {value: 0}, around = Object.fromEntries(['uBoxA', 'uBoxB', 'uProbe'].map(k => [k, {value: new T.Vector3()}])); around.uDice = dice;
const V3 = (a = [0, 0, 0]) => new T.Vector3(...a), rgb = c => new T.Color().setRGB(...c, T.LinearSRGBColorSpace);
const texs = new T.TextureLoader(), cache = {}, jobs = [];
function tex(url, colour = true) {
  return cache[url + colour] ??= (() => { let ok; jobs.push(new Promise(r => ok = r)); const t = texs.load(url, ok, undefined, () => { throw Error('cannot load ' + url); }); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (colour) t.colorSpace = T.SRGBColorSpace; return t; })();
}

// ---------- materials ----------
const swap = (chunk, a, b) => { if (!T.ShaderChunk[chunk].includes(a)) throw Error('three.js changed: ' + chunk); T.ShaderChunk[chunk] = T.ShaderChunk[chunk].replace(a, b); };
// lamps shine like flat panels: strongest straight ahead, nothing sideways
swap('lights_pars_begin', 'return smoothstep( coneCosine, penumbraCosine, angleCosine );', 'return max( angleCosine, 0.0 ) * smoothstep( coneCosine, coneCosine + 0.08, angleCosine );');
// a panel's reflection is as wide as the panel: without this every sampled point of it shows as a dot on a shiny floor
swap('lights_fragment_begin', 'SpotLight spotLight;', `SpotLight spotLight; float ownRough_ = material.roughness; material.roughness = max(ownRough_, .4);
#ifdef USE_CLEARCOAT
  float ownCoat_ = material.clearcoatRoughness; material.clearcoatRoughness = max(ownCoat_, .4);
#endif`); swap('lights_fragment_begin', '#if ( NUM_SUN_LIGHTS > 0 ) && defined( RE_Direct )', `#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
  material.roughness = ownRough_;
#ifdef USE_CLEARCOAT
  material.clearcoatRoughness = ownCoat_;
#endif
#endif
#if ( NUM_SUN_LIGHTS > 0 ) && defined( RE_Direct )`);
// at the very edge of a round thing three.js divides by almost nothing: white specks
swap('lights_fragment_begin', '( 1.0 / EssMs - 1.0 )', '( 1.0 / max( EssMs, 0.5 ) - 1.0 )');
// skin lets a little red light round the edge of the shadow
swap('lights_physical_pars_fragment', 'reflectedLight.directDiffuse += irradiance * diffuseBRDF', `
#ifdef SKIN
  irradiance = clamp( ( dot( geometryNormal, directLight.direction ) + vec3( .30, .12, .08 ) ) / vec3( 1.30, 1.12, 1.08 ), 0., 1. ) * directLight.color;
#endif
  reflectedLight.directDiffuse += irradiance * diffuseBRDF`);
// reflections know the walls: the ray is followed to the side of the room it hits, and the picture taken from the middle of the room is read there
swap('envmap_physical_pars_fragment', 'vec3 getIBLRadiance(', 'uniform vec3 uBoxA, uBoxB, uProbe; vec3 getIBLRadiance(');
swap('envmap_physical_pars_fragment', 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', `reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
  if (uBoxB.x > uBoxA.x) { vec3 w_ = (inverse(viewMatrix) * vec4(-vViewPosition, 1.)).xyz, r_ = reflectVec + vec3(1e-5); if (all(greaterThan(w_, uBoxA)) && all(lessThan(w_, uBoxB))) { vec3 a_ = max((uBoxB - w_) / r_, (uBoxA - w_) / r_); reflectVec = normalize(w_ + r_ * min(a_.x, min(a_.y, a_.z)) - uProbe); } }`);
const HEAD = `
varying vec3 vObj; uniform float uDice;
float h13(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 o = vec2(0, 1);
  return mix(mix(mix(h13(i), h13(i + o.yxx), f.x), mix(h13(i + o.xyx), h13(i + o.yyx), f.x), f.y), mix(mix(h13(i + o.xxy), h13(i + o.yxy), f.x), mix(h13(i + o.xyy), h13(i + o.yyy), f.x), f.y), f.z); }
float fbm(vec3 p) { return (vnoise(p) + .5 * vnoise(p * 2.03 + 7.) + .25 * vnoise(p * 4.01 + 3.) + .125 * vnoise(p * 8.1)) / 1.875; }
vec3 hex(int c) { return pow(vec3(c >> 16, (c >> 8) & 255, c & 255) / 255., vec3(2.2)); }
float dice() { return fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))) + uDice); }
vec3 bumped(vec3 n, float h, float side) { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), a = cross(sy, n), b = cross(n, sx); float d = dot(sx, a) * side; vec3 g = sign(d) * (dFdx(h) * a + dFdy(h) * b); return normalize(abs(d) * n - g); }
`;
/** Add code to a three.js material. color, rough, normal, end = GLSL; alpha = see-through parts are kept or dropped by chance, which averages out. */
function patch(m, {head = '', color = '', rough = '', normal = '', end = '', uniforms = {}, alpha, place} = {}) {
  m.side = T.DoubleSide; m.shadowSide = T.DoubleSide;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, around, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vObj;' + (place ? 'attribute vec3 place;' : '')).replace('#include <begin_vertex>', `#include <begin_vertex>\nvObj = ${place ? 'place' : 'position'};`);
    const put = (at, code, after = true) => { if (!code) return; if (!s.fragmentShader.includes(at)) throw Error('three.js changed: no ' + at); s.fragmentShader = s.fragmentShader.replace(at, after ? at + '\n' + code : code + '\n' + at); };
    if (m.isMeshBasicMaterial) head = 'varying vec3 vViewPosition;' + head, s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vViewPosition; varying vec3 vN;').replace('#include <project_vertex>', '#include <project_vertex>\nvViewPosition = -mvPosition.xyz; vN = normalMatrix * normal;');
    put('#include <common>', (m.isMeshBasicMaterial ? '' : '') + HEAD.replace('vec3 bumped', m.isMeshBasicMaterial ? '// ' : 'vec3 bumped') + head); put('#include <color_fragment>', color); put('#include <roughnessmap_fragment>', rough); put('#include <normal_fragment_maps>', normal); put('#include <opaque_fragment>', end, false);
    if (alpha) s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', 'if (diffuseColor.a <= dice()) discard; diffuseColor.a = 1.;');
  };
  const key = [head, color, rough, normal, end, alpha, place].join('|'); m.customProgramCacheKey = () => key; return m;
}
function material(m, place) {   // m = one entry of scene.json "mats"
  const c = rgb(m.col), U = Object.fromEntries(Object.keys(m.values || {}).map(k => [k, {value: m.values[k].v}])); let head = Object.keys(U).map(k => `uniform float ${k};`).join('');
  if (m.unlit) return Object.assign(patch(new T.MeshBasicMaterial({color: c.multiplyScalar(m.emit)}), {place, alpha: m.alpha < 1 || m.soft, head: 'varying vec3 vN;', color: `diffuseColor.a = ${m.alpha.toFixed(4)}${m.soft ? ' * pow(abs(dot(normalize(vN), normalize(vViewPosition))), 2.5)' : ''};`}), {userData: {noShadow: true}});
  const o = {color: c, roughness: m.rough ?? 1, metalness: m.metal || 0, clearcoat: m.coat || 0, clearcoatRoughness: m.tex ? .12 : .08, emissive: c, emissiveIntensity: m.emit || 0}, p = {place, uniforms: U, color: '', rough: '', normal: '', end: ''};
  if (m.trans) {   // thin glass: only the reflections and a trace of itself at the rim
    const g = patch(new T.MeshPhysicalMaterial({color: 0, roughness: Math.max(.05, m.rough), transparent: true, depthWrite: false, premultipliedAlpha: true}), {place}); const old = g.onBeforeCompile;
    g.onBeforeCompile = s => { old(s); s.fragmentShader = s.fragmentShader.replace('#include <premultiplied_alpha_fragment>', 'gl_FragColor.a = .04 + .8 * pow(1. - abs(dot(normal, normalize(vViewPosition))), 4.);'); }; g.customProgramCacheKey = () => 'glass' + !!place; g.userData.noShadow = true; return g;
  }
  if (m.bump) p.normal += `{ float s_ = ${m.scale.toFixed(2)}; float k_ = 1. - smoothstep(.25, .9, length(fwidth(vObj)) * s_); if (k_ > 0.) normal = bumped(normal, fbm(vObj * s_) * .004 * ${m.bump.toFixed(3)} * k_, faceDirection); }`;
  const uv = `vec3 fn_ = abs(cross(dFdx(vObj), dFdy(vObj))); int ax_ = fn_.z >= fn_.x && fn_.z >= fn_.y ? 2 : fn_.y > fn_.x ? 1 : 0; vec3 q_ = vObj / uSize, gx_ = dFdx(q_), gy_ = dFdy(q_);
    vec2 uv_ = ax_ == 2 ? q_.xy : ax_ == 1 ? q_.xz : q_.yz, ux_ = ax_ == 2 ? gx_.xy : ax_ == 1 ? gx_.xz : gx_.yz, uy_ = ax_ == 2 ? gy_.xy : ax_ == 1 ? gy_.xz : gy_.yz;`;
  if (m.ground) {
    const g = m.ground; Object.assign(U, {tDiff: {value: tex(m.tex.diff)}, tDisp: {value: tex(m.tex.disp, false)}, uHaze: {value: rgb(g.haze)}});
    head += 'uniform sampler2D tDiff, tDisp; uniform vec3 uHaze; vec2 ga_, gb_; float gm_, gh_;';
    p.color = `ga_ = vObj.xy / ${m.size.toFixed(3)}; { vec2 b = vObj.xy / ${(m.size * 1.73).toFixed(3)}; gb_ = mat2(.7986, .6018, -.6018, .7986) * b; } gm_ = smoothstep(.42, .58, fbm(vec3(vObj.xy * .09, 0.)));
      vec3 c_ = mix(texture2D(tDiff, ga_).rgb, texture2D(tDiff, gb_).rgb, gm_); c_ = mix(vec3(max(c_.r, max(c_.g, c_.b))), c_, ${g.sat.toFixed(3)}) * ${g.val.toFixed(3)};
      vec2 w_ = vObj.xy * ${(2.6 / m.size * 5).toFixed(3)}; float far_ = length(vViewPosition); c_ *= mix(.72 + .48 * vnoise(vec3(w_, 4.)), .96, smoothstep(10., 80., far_)); float h_ = mix(texture2D(tDisp, ga_).r, texture2D(tDisp, gb_).r, gm_); diffuseColor.rgb = c_ * diffuse * mix(1., smoothstep(.1, .45, h_), ${(Math.min(1, g.relief) * .75).toFixed(3)}); gh_ = h_;`;   // deep cracks lie in their own shadow
    p.normal = `normal = bumped(normal, gh_ * ${g.relief.toFixed(3)} * .35, faceDirection);`;
    p.end = `outgoingLight = mix(uHaze, outgoingLight, exp(-length(vViewPosition) / ${g.haze_at.toFixed(1)}));`;
  } else if (m.tex) {
    Object.assign(U, {tDiff: {value: tex(m.tex.diff)}, uSize: {value: m.size}}); head += 'uniform sampler2D tDiff, tNor, tRough; uniform float uSize;'; p.color = uv + 'diffuseColor.rgb *= textureGrad(tDiff, uv_, ux_, uy_).rgb;';
    if (m.tex.rough) U.tRough = {value: tex(m.tex.rough, false)}, p.rough = 'roughnessFactor = textureGrad(tRough, uv_, ux_, uy_).g;';
    if (m.tex.nor) U.tNor = {value: tex(m.tex.nor, false)}, p.normal = `{ vec3 t_ = textureGrad(tNor, uv_, ux_, uy_).xyz * 2. - 1.; t_.xy *= .6; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition), a_ = cross(q1, normal), b_ = cross(normal, q0), tt = a_ * ux_.x + b_ * uy_.x, bb = a_ * ux_.y + b_ * uy_.y; float d_ = max(dot(tt, tt), dot(bb, bb)); if (d_ > 0.) normal = normalize((tt * t_.x + bb * t_.y) * inversesqrt(d_) + normal * t_.z); }`;
  }
  if (m.glsl) {
    for (const [k, u] of Object.entries(m.images || {})) U[k] = {value: tex(u, false)}, head += `uniform sampler2D ${k};`;
    head += 'float roughG_; vec3 glowG_;'; p.color += `{ vec3 p = vObj, col = diffuseColor.rgb, glow = vec3(0.); float alpha = 1., rough = roughness; bool back = !gl_FrontFacing; ${m.glsl}\n diffuseColor = vec4(col, alpha); roughG_ = rough; glowG_ = glow; }`; p.rough += 'roughnessFactor = roughG_;'; p.end += 'outgoingLight += glowG_;'; p.alpha = true;
  }
  return patch(new T.MeshPhysicalMaterial(o), {...p, head});
}
function peopleMat(k) {   // k = "look" of one part of a person
  const cut = k.kind === 'cut' || k.kind === 'eyes', o = {map: k.map ? tex(k.map) : null, roughness: k.rough ?? .5}; let color = '';
  if (k.nor) o.normalMap = tex(k.nor, false);
  if (k.kind === 'skin') Object.assign(o, {color: rgb(k.warm), roughness: .47, specularIntensity: .7}); if (k.kind === 'eyes') Object.assign(o, {roughness: .25, clearcoat: 1, clearcoatRoughness: .03});
  if (k.tint) color = k.keep != null || !k.map ? `diffuseColor.rgb = mix(uTint, diffuseColor.rgb, ${(k.keep || 0).toFixed(3)});` : `diffuseColor.rgb = uTint * dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)) * ${((k.val || 1) / k.lum).toFixed(4)};`;
  if (k.val) color += 'diffuseColor.a = min(1., diffuseColor.a * 2.5);', o.specularIntensity = .5;   // hair: full strands, or the head shows through the fringe
  const m = patch(new T.MeshPhysicalMaterial(o), {head: k.tint ? 'uniform vec3 uTint;' : '', color, uniforms: k.tint ? {uTint: {value: rgb(k.tint)}} : {}, alpha: cut});
  if (k.kind === 'skin') m.defines.SKIN = 1; if (cut) m.alphaTest = .5; return m;
}

// ---------- the scene ----------
let S, bin, scene, cam, renderer, sky, sunLight, world; const spots = [], points = [], people = [], movers = [], shapes = [], lamps = [], lights = [], matCache = {};
const arr = ([k, at, n]) => new ({f: Float32Array, u: Uint32Array, h: Uint16Array, b: Uint8Array}[k])(bin, at, n);
const track = d => ({v: d.v, a: d.a && arr(d.a)}), read = (k, f) => k.a ? k.a[f] : k.v;
function geometry(g) {
  if (g.made) return g.made; const b = g.made = new T.BufferGeometry(), set = (n, a, k) => b.setAttribute(n, new T.BufferAttribute(arr(a), k)); set('position', g.pos, 3); set('normal', g.nrm, 3); b.setIndex(new T.BufferAttribute(arr(g.tri), 1));
  if (g.uv) set('uv', g.uv, 2); if (g.place) set('place', g.place, 3); if (g.bone) set('skinIndex', g.bone, 4), set('skinWeight', g.weight, 4); g.groups.forEach(q => b.addGroup(...q)); return b;
}
const mats = (o, place) => { const L = o.mats.map(i => matCache[i + (place ? 'p' : '')] ??= material(S.mats[i], place)); return L; };
function bent(g) { const c = g.clone(); c.base = [g.attributes.position.array.slice(), g.attributes.normal.array.slice()]; return c; }   // a copy whose points may move
async function build() {
  world = new T.Group(); scene.add(world); const nodes = S.objects.map(() => new T.Group()), gltf = new GLTFLoader(), fonts = {}, libs = {};
  for (const [i, o] of S.objects.entries()) {
    const n = nodes[i]; (o.up < 0 ? world : nodes[o.up]).add(n); n.position.set(...o.at.slice(0, 3)); n.quaternion.set(...o.at.slice(3, 7)); n.scale.set(...o.at.slice(7));
    if (o.trs) movers.push({n, a: arr(o.trs)}); let body = null;
    if (o.kind === 'mesh') {
      const L = mats(o, o.geo.place); let g = geometry(o.geo);
      if (o.morph) { g = bent(g); shapes.push({g, to: arr(o.geo.morph), w: track(o.morph)}); }
      body = new T.Mesh(g, L.length > 1 ? L : L[0]);
    } else if (o.kind === 'text') {
      const font = fonts[o.font] ??= new Font(new TTFLoader().parse(await (await fetch(o.font)).arrayBuffer())); body = new T.Group();
      o.body.split('\n').forEach((s, j) => { const g = new TextGeometry(s, {font, size: o.size * font.data.resolution / (font.data.boundingBox.yMax - font.data.boundingBox.yMin), depth: o.depth * 2, curveSegments: 8, bevelEnabled: false}); g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, -j * o.size * o.line, -o.depth); body.add(new T.Mesh(g, mats(o)[0])); });
      const b = new T.Box3().setFromObject(body); body.children.forEach(m => m.geometry.translate(0, -(b.min.y + b.max.y) / 2, 0));
    } else if (o.kind === 'lib') {
      const src = (libs[o.src] ??= (await gltf.loadAsync(o.src)).scene).clone(); src.rotation.x = Math.PI / 2; body = new T.Group(); body.add(src); body.updateMatrixWorld(true); const b = new T.Box3().setFromObject(src, true), k = o.height ? o.height / (b.max.z - b.min.z) : 1; src.position.set(-(b.min.x + b.max.x) / 2, -(b.min.y + b.max.y) / 2, -b.min.z).multiplyScalar(k); src.scale.multiplyScalar(k);
      src.traverse(m => { if (m.isMesh && !m.material.userData.done) { const cut = m.material.transparent || m.material.alphaTest > 0; m.material.transparent = false; patch(m.material, {alpha: cut}); if (cut) m.material.alphaTest = .5; m.material.userData.done = 1; } });
    } else if (o.kind === 'skin') {
      body = new T.Group(); const nb = o.rest[2] / 3, sk = new T.Skeleton(Array.from({length: nb}, () => new T.Bone())); sk.update = () => {}; sk.computeBoneTexture(); const P = {sk, nb, a: arr(o.bones), rest: arr(o.rest), units: o.units.map(arr), parts: []}; people.push(P); body.userData.person = 1;
      for (const q of o.parts) {
        const has = q.units.some(Boolean); let g = geometry(q); if (has) { g = bent(g); P.parts.push({g, u: q.units.map(x => x && x.map(arr))}); }
        const m = new T.SkinnedMesh(g, peopleMat(q.look)); m.bindMode = 'detached'; m.bind(sk, new T.Matrix4()); m.boundingSphere = new T.Sphere(V3([0, 0, 1]), 1.7); body.add(m);
      }
    } else if (o.kind === 'light') { const l = {n, o, e: track(o.energy), vis: null}; lights.push(l); body = new T.Object3D(); l.body = body; }
    if (body) { n.add(body); body.traverse(m => { if (m.isMesh) { m.castShadow = ![m.material].flat()[0].userData.noShadow; m.receiveShadow = true; } }); if (Array.isArray(o.vis)) lamps.push({m: body, a: arr(o.vis)}); else body.visible = !!o.vis; }
  }
  for (const [k, m] of Object.entries(matCache)) { const d = S.mats[parseInt(k)]; m.track = Object.entries(d.values || {}).filter(([, v]) => v.a).map(([n, v]) => [n, track(v)]); m.U = {}; const old = m.onBeforeCompile; m.onBeforeCompile = s => { old(s); m.U = s.uniforms; }; }
  if (S.world) {
    const w = S.world, a = new Uint16Array(await (await fetch(w.sky)).arrayBuffer()), t = new T.DataTexture(a, w.w, w.h, T.RGBAFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = T.RepeatWrapping; t.needsUpdate = true;
    sky = new T.Mesh(new T.BoxGeometry(2, 2, 2), new T.ShaderMaterial({side: T.BackSide, depthWrite: false, uniforms: {t: {value: t}, rot: {value: w.rot}, k: {value: w.strength}, seen: {value: 1}, g: {value: V3([w.sat ?? 1, w.gamma ?? 1, 0])}, tint: {value: rgb(w.tint || [1, 1, 1])}},
      vertexShader: 'varying vec3 d; void main() { d = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
      fragmentShader: `varying vec3 d; uniform sampler2D t; uniform float rot, k, seen; uniform vec3 g, tint; void main() { vec3 n = normalize(d); vec2 uv = vec2(.5 - (atan(n.y, n.x) + rot) / 6.2831853, .5 - asin(clamp(n.z, -1., 1.)) / 3.14159265); vec3 c = textureLod(t, uv, 0.).rgb;
        if (seen > .5) { float v = max(c.r, max(c.g, c.b)); c = pow(max(mix(vec3(v), c, g.x), 0.), vec3(g.y)) * tint; } gl_FragColor = vec4(c * k, 1.); }`}));
    sky.frustumCulled = false; sky.renderOrder = -1; scene.add(sky);
  }
  if (lights.some(l => l.o.type === 'sun')) { sunLight = new T.DirectionalLight(0xffffff, 0); sunLight.castShadow = true; sunLight.shadow.mapSize.set(4096, 4096); sunLight.shadow.bias = -.0004; sunLight.shadow.normalBias = .02; scene.add(sunLight, sunLight.target); }
  if (lights.some(l => l.o.type === 'area')) for (let i = 0; i < SPOTS; i++) { const s = new T.SpotLight(0xffffff, 0, 0, T.MathUtils.degToRad(76), 1, 2); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.shadow.camera.near = .05; s.shadow.camera.far = 25; s.shadow.bias = -.0006; s.shadow.normalBias = .015; scene.add(s, s.target); spots.push(s); }
  const np = Math.min(POINTS, lights.filter(l => l.o.type === 'point').length); for (let i = 0; i < np; i++) { const p = new T.PointLight(0xffffff, 0, 0, 2); scene.add(p); points.push(p); }
  await Promise.all(jobs);
}

// ---------- one moment ----------
const qa = new T.Quaternion(), qb = new T.Quaternion(), va = new T.Vector3(), vb = new T.Vector3(), m4 = new T.Matrix4(), one = V3([1, 1, 1]);
function still(f) {   // what counts for the whole frame
  for (const {m, a} of lamps) m.visible = !!a[f];
  for (const m of Object.values(matCache)) for (const [n, t] of m.track) if (m.U[n]) m.U[n].value = read(t, f); else m.needsUpdate = true;
  for (const {g, to, w} of shapes) { const k = read(w, f); if (g.k === k) continue; g.k = k; const p = g.attributes.position, b = g.base[0]; for (let i = 0; i < b.length; i++) p.array[i] = b[i] + to[i] * k; p.needsUpdate = true; if (k) g.computeVertexNormals(); }
  for (const P of people) {
    const w = P.units.map(u => u[f]), key = w.join(); if (P.key === key) continue; P.key = key;
    for (const {g, u} of P.parts) { const p = g.attributes.position, n = g.attributes.normal; p.array.set(g.base[0]); n.array.set(g.base[1]); u.forEach((x, j) => { if (!x || !w[j]) return; const [ix, d, dn] = x; for (let i = 0; i < ix.length; i++) for (let c = 0; c < 3; c++) p.array[ix[i] * 3 + c] += d[i * 3 + c] * w[j], n.array[ix[i] * 3 + c] += dn[i * 3 + c] * w[j]; }); p.needsUpdate = n.needsUpdate = true; }
  }
}
function moment(f, u) {   // u = 0 shutter opens, 1 shutter shuts
  for (const {n, a} of movers) { const i = f * 20, j = i + 10; n.position.set(a[i], a[i + 1], a[i + 2]).lerp(va.set(a[j], a[j + 1], a[j + 2]), u); n.quaternion.set(a[i + 3], a[i + 4], a[i + 5], a[i + 6]).slerp(qa.set(a[j + 3], a[j + 4], a[j + 5], a[j + 6]), u); n.scale.set(a[i + 7], a[i + 8], a[i + 9]).lerp(va.set(a[j + 7], a[j + 8], a[j + 9]), u); }
  for (const {sk, nb, a, rest} of people) {
    const at = f * 2 * nb * 7, B = sk.boneMatrices;
    for (let k = 0; k < nb; k++) { const i = at + k * 7, j = i + nb * 7; va.set(a[i], a[i + 1], a[i + 2]).lerp(vb.set(a[j], a[j + 1], a[j + 2]), u); qa.set(a[i + 3], a[i + 4], a[i + 5], a[i + 6]).slerp(qb.set(a[j + 3], a[j + 4], a[j + 5], a[j + 6]), u); m4.compose(vb.set(rest[k * 3], rest[k * 3 + 1], rest[k * 3 + 2]).applyQuaternion(qa).negate().add(va), qa, one).toArray(B, k * 16); }
    sk.boneTexture.needsUpdate = true;
  }
  world.updateMatrixWorld(true);
}
const R2 = (i, d) => ((i + .5) * [.7548776662, .5698402909, .8191725134, .6710436067, .5497004779, .4503, .3247, .2392][d] + d * .137) % 1;   // evenly spread numbers, a set for every use
function light(f, i, N, p, reach) {   // lamps for sample i of N, seen from p
  const on = k => lights.filter(l => l.o.type === k && l.body.visible && read(l.e, f) > 0), A = on('area').filter(l => l.n.getWorldPosition(va).distanceTo(p) < 11), M = A.length;
  spots.forEach((s, j) => {
    if (j >= M) { s.intensity = 0; s.castShadow = true; return; } const n = Math.min(SPOTS, M), k = (i * n + j) % M, l = A[k]; let c = 0; for (let q = 0; q < N * n; q++) if (q % M === k) c++;
    const z = [l.o.size].flat(), sx = z[0], sy = z[1] ?? z[0], r = i * 7 + k * 3; s.position.set((R2(r, 0) - .5) * sx, (R2(r, 1) - .5) * sy, 0); l.n.localToWorld(s.position); l.n.getWorldQuaternion(qa); s.target.position.set(0, 0, -1).applyQuaternion(qa).add(s.position); s.intensity = read(l.e, f) / 4 * N / c; s.color.setRGB(...l.o.col, T.LinearSRGBColorSpace);
  });
  const Q = on('point').map(l => [l, l.n.getWorldPosition(new T.Vector3())]).filter(x => x[1].distanceTo(p) < 14).sort((a, b) => a[1].distanceTo(p) - b[1].distanceTo(p));
  points.forEach((s, j) => { const x = Q[j]; if (!x) { s.intensity = 0; return; } s.intensity = read(x[0].e, f) / (4 * Math.PI); s.color.setRGB(...x[0].o.col, T.LinearSRGBColorSpace); s.position.copy(x[1]); });
  if (sunLight) {
    const l = on('sun')[0]; sunLight.intensity = l ? read(l.e, f) : 0;
    if (l) { l.n.getWorldQuaternion(qa); const a = l.o.size / 2 * Math.sqrt(R2(i, 6)), b = R2(i, 7) * 2 * Math.PI; va.set(Math.tan(a) * Math.cos(b), Math.tan(a) * Math.sin(b), -1).applyQuaternion(qa).normalize(); sunLight.color.setRGB(...l.o.col, T.LinearSRGBColorSpace); sunLight.target.position.copy(p); sunLight.position.copy(p).addScaledVector(va, -60 - reach); const c = sunLight.shadow.camera; c.left = c.bottom = -reach; c.right = c.top = reach; c.near = 1; c.far = 120 + reach * 2; c.updateProjectionMatrix(); sunLight.shadow.normalBias = reach / 1200; }
  }
}

// ---------- the camera and the picture ----------
const quad = new T.Mesh(new T.PlaneGeometry(2, 2)), flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false;
const pass = (fragmentShader, uniforms, extra) => new T.ShaderMaterial({fragmentShader, uniforms, vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', depthTest: false, depthWrite: false, ...extra});
const draw = (m, target, face) => { quad.material = m; renderer.setRenderTarget(target, face); renderer.render(quad, flat); };
const add = pass(`varying vec2 vUv; uniform sampler2D t, z; uniform vec2 tanHalf, size, jit, planes; uniform float lens, k, ao, seed;
float depth(vec2 uv) { float d = textureLod(z, uv, 0.).r; return planes.x * planes.y / (planes.y - d * (planes.y - planes.x)); }
vec3 at(vec2 uv) { float d = depth(uv); return vec3((uv * 2. - 1.) * tanHalf * d, -d); }
void main() {
  vec2 uv = vUv;
  if (lens > 0.) { vec2 f = (vUv - .5) * vec2(20.25, 36.) + jit; float r = length(f), a = 2. * asin(min(1., r / (2. * lens))); uv = (r > 1e-4 ? f / r * tan(a) : f) / tanHalf * .5 + .5; }
  vec3 c = min(textureLod(t, uv, 0.).rgb, vec3(12.)); if (!(c.r >= 0. && c.g >= 0. && c.b >= 0.)) c = vec3(0.);
  if (ao > 0.) {
    vec3 p = at(uv);
    if (-p.z < min(planes.y * .5, 60.)) {
      vec2 e = 1.5 / size; vec3 r = at(uv + vec2(e.x, 0.)), l = at(uv - vec2(e.x, 0.)), u = at(uv + vec2(0., e.y)), d = at(uv - vec2(0., e.y)); vec3 n = normalize(cross(abs(r.z - p.z) < abs(p.z - l.z) ? r - p : p - l, abs(u.z - p.z) < abs(p.z - d.z) ? u - p : p - d));
      float o = 0., g = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))) + seed * .61803399) * 6.2831853;
      for (int i = 0; i < 6; i++) { float q = (float(i) + fract(seed * .7549 + .5)) / 6., w = g + float(i) * 2.399963; vec2 s = min(ao * q / -p.z, .45) * vec2(cos(w), sin(w)) / tanHalf * .5; vec3 v = at(clamp(uv + s, .001, .999)) - p; float h = length(v) + 1e-4; o += max(0., dot(v, n) / h - .08) * (1. - smoothstep(.4, 1., h / ao)); }
      c *= max(0., 1. - o / 6. * 1.7);
    }
  }
  gl_FragColor = vec4(c * k, 1.);
}`, Object.fromEntries('t z tanHalf size jit planes lens k ao seed'.split(' ').map(k => [k, {value: /tan|size|jit|pla/.test(k) ? new T.Vector2() : /[tz]$/.test(k) && k.length < 2 ? null : 0}])), {blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, transparent: true});
const copy = pass('varying vec2 vUv; uniform sampler2D t; void main() { gl_FragColor = texture2D(t, vUv); }', {t: {value: null}});
// the film look: AgX with a bit more contrast (1.2 round .4 on its 25-stop log scale)
const develop = pass(`varying vec2 vUv; uniform sampler2D t; uniform float ev;
vec3 s_(vec3 x) { vec3 a = x * x, b = a * a; return 15.5 * b * a - 40.14 * b * x + 31.96 * b - 6.868 * a * x + .4298 * a + .1191 * x - .00232; }
void main() {
  vec3 c = texture2D(t, vUv).rgb * exp2(ev); c = mat3(.6274, .0691, .0164, .3293, .9195, .0880, .0433, .0113, .8956) * c;
  c = mat3(.856627153315983, .137318972929847, .11189821299995, .0951212405381588, .761241990602591, .0767994186031903, .0482516061458583, .101439036467562, .811302368396859) * c;
  c = (log2(max(c, 1e-10)) + 12.47393) / 25.; c = (c - .4) * 1.2 + .4; c = s_(clamp(c * 25. / 16.5, 0., 1.));
  c = mat3(1.1271005818144368, -.1413297634984383, -.14132976349843826, -.11060664309660323, 1.157823702216272, -.11060664309660294, -.016493938717834573, -.016493938717834257, 1.2519364065950405) * c;
  c = mat3(1.6605, -.1246, -.0182, -.5876, 1.1329, -.1006, -.0728, -.0083, 1.1187) * pow(max(c, 0.), vec3(2.2)); c = clamp(c, 0., 1.);
  c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); gl_FragColor = vec4(c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255., 1.);
}`, {t: {value: null}, ev: {value: 0}});
let rt, acc, probes = [];
function inside(r) { const R = S.rooms[r]; scene.environment = probes[r] || null; if (!R) return; around.uBoxA.value.set(R.at[0] - R.w / 2 - .06, R.at[1] - R.d / 2 - .06, -.02); around.uBoxB.value.set(R.at[0] + R.w / 2 + .06, R.at[1] + R.d / 2 + .06, R.h + .02); around.uProbe.value.set(...R.at, 1.4); }
function aimCamera(f, i, N, u, W, H) {
  const a = S.keys, s = f * 20, e = s + 10, L = k => a[s + k] + (a[e + k] - a[s + k]) * u, curved = S.camera.lens === 'curved', fov = T.MathUtils.degToRad(L(7)), focus = Math.max(.05, L(8)), lens = curved ? 9 / Math.sin(fov / 4) : 18 / Math.tan(fov / 2);
  qa.set(a[s + 3], a[s + 4], a[s + 5], a[s + 6]); qb.set(a[e + 3], a[e + 4], a[e + 5], a[e + 6]); cam.quaternion.copy(qa.slerp(qb, u)); cam.position.set(L(0), L(1), L(2));
  let hx, hy; if (curved) { const r = Math.hypot(18, 10.125), t = Math.tan(2 * Math.asin(r / 2 / lens)) * 1.01; hx = t * 10.125 / r; hy = t * 18 / r; } else hy = 18 / lens, hx = hy * 9 / 16;
  const n = Math.max(S.camera.near, Math.min(.3, focus * .02)), far = curved ? 80 : 20000, q = R2(i, 2) * 2 * Math.PI, r = Math.sqrt(R2(i, 3)) * lens / 2000 / L(9), dx = r * Math.cos(q), dy = r * Math.sin(q), tent = v => v < .5 ? Math.sqrt(2 * v) - 1 : 1 - Math.sqrt(2 - 2 * v), jx = tent(R2(i, 0)), jy = tent(R2(i, 1));
  cam.near = n; cam.far = far; cam.position.add(va.set(dx, dy, 0).applyQuaternion(cam.quaternion)); cam.updateMatrixWorld(true);
  const px = 2 * (R2(i, 4) - .5) / rt.width, py = 2 * (R2(i, 5) - .5) / rt.height;
  cam.projectionMatrix.set(1 / hx, 0, -dx / hx / focus + (curved ? 0 : 2 * jx / W), 0, 0, 1 / hy, -dy / hy / focus + (curved ? 0 : 2 * jy / H), 0, 0, 0, -(far + n) / (far - n), -2 * far * n / (far - n), 0, 0, -1, 0); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  const U = add.uniforms; U.tanHalf.value.set(hx, hy); U.size.value.set(rt.width, rt.height); U.planes.value.set(n, far); U.lens.value = curved ? lens : 0; U.jit.value.set(jx * 20.25 / W, jy * 36 / H); return {focus, fov};
}
const inRoom = p => { let b = 0, d = 1e9; S.rooms.forEach((r, i) => { const x = Math.max(Math.abs(p.x - r.at[0]) - r.w / 2, Math.abs(p.y - r.at[1]) - r.d / 2, 0); if (x < d) d = x, b = i; }); return b; };
/** Bounced light: a small picture all round from the middle of each room, taken again and again so light bounces from wall to wall. */
function probe() {
  const size = 128, a2 = new T.WebGLRenderTarget(size, size, {type: T.FloatType, depthBuffer: false}), one2 = new T.WebGLRenderTarget(size, size, {type: T.HalfFloatType}), pm = new T.PMREMGenerator(renderer), N = 12, U = add.uniforms, at = S.rooms.length ? S.rooms.map(r => V3([...r.at, 1.4])) : [V3([0, 0, 3])];
  still(0); moment(0, 0); const hide = []; world.traverse(o => { if (o.userData.person && o.visible) hide.push(o), o.visible = false; }); if (sky) sky.material.uniforms.seen.value = 0;
  at.forEach((p, r) => {
    let env = null; const c = new T.CubeCamera(.05, 9000, new T.WebGLCubeRenderTarget(size, {type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter})); c.position.copy(p); c.coordinateSystem = renderer.coordinateSystem; c.updateCoordinateSystem(); c.updateMatrixWorld(true);
    for (let b = 0; b < 3; b++) {
      probes[r] = env?.texture; inside(r); c.children.forEach((k, face) => { renderer.setRenderTarget(a2); renderer.clear(); for (let i = 0; i < N; i++) { seed.value = i; dice.value = i / N; light(0, i, N, p, S.rooms[r] ? Math.hypot(S.rooms[r].w, S.rooms[r].d) / 2 + 1 : 40); renderer.setRenderTarget(one2); renderer.clear(); renderer.render(scene, k); U.t.value = one2.texture; U.lens.value = 0; U.ao.value = 0; U.k.value = 1 / N; draw(add, a2); } copy.uniforms.t.value = a2.texture; draw(copy, c.renderTarget, face); });
      c.renderTarget.texture.needsPMREMUpdate = true; const next = pm.fromCubemap(c.renderTarget.texture); env?.dispose(); env = next;
    } probes[r] = env.texture;
  });
  hide.forEach(o => o.visible = true); if (sky) sky.material.uniforms.seen.value = 1; renderer.setRenderTarget(null);
}
/** How many pixels the fastest thing travels while the shutter is open. */
function sweep(f, W, H) {
  const at = [0, 1].map(u => {
    const P = []; moment(f, u); aimCamera(f, 0, 1, u, W, H); m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    world.traverseVisible(o => { if (!o.isMesh || o.isSkinnedMesh) return; const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); const {center: c, radius: r} = g.boundingSphere; for (const [x, y, z] of [[r, 0, 0], [-r, 0, 0], [0, r, 0], [0, -r, 0], [0, 0, r], [0, 0, -r]]) { va.set(c.x + x, c.y + y, c.z + z).applyMatrix4(o.matrixWorld); const w = -vb.copy(va).applyMatrix4(cam.matrixWorldInverse).z; va.applyMatrix4(m4); P.push(w > .05 && Math.abs(va.x) < 1.2 && Math.abs(va.y) < 1.2 && r < 20 ? [va.x * W / 2, va.y * H / 2] : null); } }); return P;
  });
  return at[0].reduce((m, a, i) => a && at[1][i] ? Math.max(m, Math.hypot(a[0] - at[1][i][0], a[1] - at[1][i][1])) : m, 0);
}
function picture(f, W, H, samples) {
  const a = S.keys, s = f * 20, e = s + 10; qa.set(a[s + 3], a[s + 4], a[s + 5], a[s + 6]); qb.set(a[e + 3], a[e + 4], a[e + 5], a[e + 6]); const go = qa.angleTo(qb) * H / T.MathUtils.degToRad(a[s + 7]) + Math.hypot(a[e] - a[s], a[e + 1] - a[s + 1], a[e + 2] - a[s + 2]) / a[s + 8] * H, N = (still(f), Math.round(Math.min(samples * 2.5, Math.max(samples, go / 3, sweep(f, W, H) / 1.5))));   // a fast swing needs more moments, or it shows as steps
  renderer.setRenderTarget(acc); renderer.clear(); const U = add.uniforms;
  for (let i = 0; i < N; i++) {
    seed.value = i; dice.value = i / N; const u = (i * 0.61803399 + .5 / N) % 1; moment(f, u); const {focus} = aimCamera(f, i, N, u, W, H), p = va.clone().copy(cam.position), r = S.rooms.length ? inRoom(p) : 0, R = S.rooms[r]; inside(r);
    const mid = R ? V3([...R.at, 1.4]) : p.clone().add(V3([0, 0, -1]).applyQuaternion(cam.quaternion).multiplyScalar(focus)); light(f, i, N, mid, R ? Math.hypot(R.w, R.d) / 2 + 1 : Math.min(60, Math.max(3, focus * 1.4)));
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, cam); U.t.value = rt.texture; U.z.value = rt.depthTexture; U.k.value = 1 / N; U.ao.value = .4; U.seed.value = i; draw(add, acc);
  }
  develop.uniforms.t.value = acc.texture; develop.uniforms.ev.value = S.exposure; draw(develop, null); return N;
}
export async function main(say) {
  const job = await (await fetch('./job')).json(), [W, H] = job.size;
  if (job.sky) { const i = new EXRLoader().setDataType(T.FloatType).parse(await (await fetch(job.sky)).arrayBuffer()); if (i.data.length !== i.width * i.height * 4) throw Error('unexpected kind of sky picture'); await fetch('./frame/' + i.width, {method: 'POST', body: i.data}); return say('done', ''); }
  renderer = new T.WebGLRenderer({antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true}); renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.outputColorSpace = T.LinearSRGBColorSpace; renderer.autoClear = false; renderer.setClearColor(0, 1); renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; document.body.append(renderer.domElement);
  const gl = renderer.getContext(), info = gl.getExtension('WEBGL_debug_renderer_info'); say('gpu', info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : 'unknown');
  [S, bin] = await Promise.all([fetch('./p/scene/scene.json').then(r => r.json()), fetch('./p/scene/scene.bin').then(r => r.arrayBuffer())]); S.keys = arr(S.camera.keys); scene = new T.Scene(); cam = new T.PerspectiveCamera(); scene.matrixAutoUpdate = false; scene.environmentIntensity = .8;
  const k = S.camera.lens === 'curved' ? 1.35 : 1, hw = Math.min(4096, Math.round(W * k * 1.1)), hh = Math.min(4096, Math.round(H * k)); rt = new T.WebGLRenderTarget(hw, hh, {type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthTexture: new T.DepthTexture(hw, hh, T.FloatType)}); acc = new T.WebGLRenderTarget(W, H, {type: gl.getExtension('EXT_float_blend') ? T.FloatType : T.HalfFloatType, depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter});
  await build(); probe(); await say('ready', ''); const out = new Set();
  for (const f of job.frames) {
    picture(f - 1, W, H, job.samples); const blob = await new Promise(r => renderer.domElement.toBlob(r, 'image/png')); const p = fetch(`./frame/${String(f).padStart(5, '0')}`, {method: 'POST', body: blob}).then(r => { if (!r.ok) throw Error('frame was refused'); out.delete(p); }); out.add(p); if (out.size > 3) await Promise.race(out);
  }
  await Promise.all(out); await say('done', '');
}
