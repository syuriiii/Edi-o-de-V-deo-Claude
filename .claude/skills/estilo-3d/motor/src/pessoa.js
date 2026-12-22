// Personagem próprio, com as mesmas juntas do human.js da skill (serve em setPose / lerpPose / ikArm)
import * as THREE from 'three';
import { smin, smax, elip, capsula, malha } from './sdf.js';
let M = null; const cache = {};
const std = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.6, ...o });
export function mats() { return M ||= {
  pele: std(0xe0a07c, { roughness: 0.5, sheen: 0.7, sheenColor: new THREE.Color(0xff9f80), sheenRoughness: 0.45, clearcoat: 0.06 }),
  cabelo: std(0x3b2213, { roughness: 0.62, sheen: 0.5, sheenColor: new THREE.Color(0x9a6a45) }), camisa: std(0xf2b31b, { roughness: 0.85, sheen: 0.5, sheenColor: new THREE.Color(0xffe39a) }),
  jeans: std(0x2c4a78, { roughness: 0.9, sheen: 0.4, sheenColor: new THREE.Color(0x7fa4d8) }), branco: std(0xffffff, { roughness: 0.2, clearcoat: 1 }), sola: std(0xf4f4f2), tenis: std(0xd33b2f, { roughness: 0.55 }),
  iris: std(0x3f7a4c, { roughness: 0.2, clearcoat: 1 }), preto: std(0x0c0808, { roughness: 0.25, clearcoat: 1 }), boca: std(0x4a1214, { roughness: 0.8 }), lingua: std(0xc65a58), cinto: std(0x3a2618) }; }
const sombra = o => { o.traverse(c => { if (c.isMesh) c.castShadow = c.receiveShadow = true; }); return o; };
const mesh = (g, m, p = [0, 0, 0], pai) => { const o = new THREE.Mesh(g, m); o.position.set(...p); pai && pai.add(o); return o; };
const esf = (r, m, p, s, pai) => { const o = mesh(new THREE.SphereGeometry(r, 40, 28), m, p, pai); s && o.scale.set(...s); return o; };

/* mão: pulso na origem, dedos em -Y, palma em +Z. curl 0 = aberta, 1 = fechada. lado +1 esquerda / -1 direita */
function geoMao(lado, curl, passo = 0.0026) {
  const k = `m${lado}${curl}${passo}`; if (cache[k]) return cache[k];
  const ds = []; [[-0.029, 0.062, .92], [-0.0095, 0.07, 1], [0.0105, 0.066, .97], [0.029, 0.052, .82]].forEach(([x, L, e], i) => { let a = 0.12, y = -0.088, z = 0.002, r = 0.0115 * (i == 3 ? .88 : 1); const segs = []; [0.042 * e, 0.03 * e, 0.024 * e].forEach((l, s) => { a += [1.15, 1.45, 0.95][s] * curl + 0.06; const y2 = y - Math.cos(a) * l, z2 = z + Math.sin(a) * l; segs.push([[x * (1 + (1 - curl) * .12 * s), y, z], [x * (1 + (1 - curl) * .12 * (s + 1)), y2, z2], r * (1 - s * .07), r * (1 - (s + 1) * .07)]); y = y2; z = z2; }); ds.push(segs); });
  // polegar
  const px = -lado * 0.03, c = curl; const p0 = [px, -0.03, 0.008], p1 = [px - lado * 0.022 * (1 - c * .6), -0.058, 0.022 + c * .01], p2 = [px - lado * (0.036 - c * .05), -0.084, 0.034 + c * .012], p3 = [px - lado * (0.042 - c * .078), -0.105 + c * .014, 0.04 + c * .008];
  const f = (x, y, z) => { let d = elip(x, y, z, [0, -0.056, 0], [0.043, 0.046, 0.0185]); d = smin(d, capsula(x, y, z, [0, 0.03, 0], [0, -0.03, 0], 0.0255, 0.026), 0.03);
    let g = 9; for (const s of ds) { let q = 9; for (const [a, b, ra, rb] of s) q = Math.min(q, capsula(x, y, z, a, b, ra, rb)); g = smin(g, q, 0.0035); } d = smin(d, g, 0.014);
    let t = capsula(x, y, z, p0, p1, 0.0175, 0.0145); t = smin(t, capsula(x, y, z, p1, p2, 0.0142, 0.0125), 0.006); t = smin(t, capsula(x, y, z, p2, p3, 0.0125, 0.0105), 0.004); return smin(d, t, 0.012); };
  return cache[k] = malha(f, [-0.095, -0.215, -0.04], [0.095, 0.04, 0.125], passo);
}
export function mao(lado, curl, mat = mats().pele, passo) { const g = new THREE.Group(); mesh(geoMao(lado, curl, passo), mat, [0, 0, 0], g); return sombra(g); }
/* braço gigante: mão + antebraço comprido para cima (+Y) */
export function bracoGigante(lado, curl) { const g = mao(lado, curl, mats().pele, 0.0022); const p = [[0, .024], [.05, .027], [.14, .036], [.24, .046], [.34, .05], [.8, .058]].map(([y, r]) => new THREE.Vector2(r, y)); const a = mesh(new THREE.LatheGeometry(new THREE.SplineCurve(p).getPoints(40), 48), mats().pele, [0, 0, 0], g); a.scale.z = .86; const m = mesh(new THREE.CylinderGeometry(.078, .07, .5, 48), mats().camisa, [0, .62, 0], g); return sombra(g); }

function cabeca() {
  const m = mats(), H = new THREE.Group();
  if (!cache.cab) { const f = cache.fcab = (ax, y, z) => { const x = Math.abs(ax); let d = elip(x, y, z, [0, 0.125, -0.008], [0.098, 0.112, 0.108]);
      d = smin(d, elip(x, y, z, [0, 0.055, 0.022], [0.079, 0.073, 0.08]), 0.05); d = smin(d, elip(x, y, z, [0, -0.004, 0.058], [0.046, 0.032, 0.046]), 0.045); d = smin(d, elip(x, y, z, [0.045, 0.062, 0.058], [0.032, 0.027, 0.032]), 0.035);
      d = smax(d, -elip(x, y, z, [0.038, 0.112, 0.118], [0.026, 0.024, 0.024]), 0.022); d = smin(d, capsula(x, y, z, [0.016, 0.146, 0.09], [0.058, 0.144, 0.074], 0.01), 0.025);
      let n = capsula(x, y, z, [0, 0.112, 0.094], [0, 0.076, 0.117], 0.0085, 0.0145); n = smin(n, elip(x, y, z, [0.0125, 0.07, 0.106], [0.0105, 0.009, 0.0125]), 0.012); d = smin(d, n, 0.018);
      let o = elip(x, y, z, [0.1, 0.092, -0.008], [0.013, 0.032, 0.022]); o = smax(o, -elip(x, y, z, [0.112, 0.094, 0.002], [0.009, 0.02, 0.012]), 0.008); d = smin(d, o, 0.012);
      return smin(d, capsula(x, y, z, [0, 0.03, -0.022], [0, -0.12, -0.03], 0.043, 0.049), 0.035); }; cache.cab = malha(f, [-0.13, -0.11, -0.135], [0.13, 0.25, 0.15], 0.0034); }
  mesh(cache.cab, m.pele, [0, 0, 0], H);
  // cabelo
  if (!cache.cabelo) { const f = (x, y, z) => { let d = elip(x, y, z, [0, 0.14, -0.017], [0.108, 0.114, 0.116]); const ondas = 0.0022 * Math.sin(x * 210 + Math.sin(z * 40) * 2 + y * 40); d += ondas;
      [[-0.05, 0.225, 0.062, .04], [-0.012, 0.245, 0.074, .044], [0.034, 0.24, 0.07, .04], [0.066, 0.215, 0.05, .034], [0, 0.245, 0.01, .055]].forEach(([a, b, c, r]) => { d = smin(d, elip(x, y, z, [a, b, c], [r * 1.05, r * .72, r]) + ondas, 0.022); });
      const linha = 0.172 + 0.012 * Math.cos(x * 24) - Math.max(0, Math.abs(x) - .07) * 1.6; const frente = Math.max(linha - y, z - (-0.012) > 0 ? linha - y : -1); d = smax(d, z > -0.03 ? (linha - y) * Math.min(1, (z + 0.03) / 0.03) : -0.02, 0.012); return smax(d, 0.045 - y, 0.02); }; cache.cabelo = malha(f, [-0.13, 0.02, -0.15], [0.13, 0.3, 0.14], 0.0036); }
  mesh(cache.cabelo, m.cabelo, [0, 0, 0], H); for (const s of [-1, 1]) esf(0.016, m.cabelo, [s * 0.094, 0.125, 0.014], [.35, 1.7, .8], H);
  // olhos
  const olhos = [], palp = [], sob = [];
  for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 0.0385, 0.112, 0.0785); H.add(g); esf(0.0255, m.branco, [0, 0, 0], [1, 1.06, .92], g); const o = new THREE.Group(); g.add(o); esf(0.0125, m.iris, [0, 0, 0.0185], [1, 1, .5], o); esf(0.0066, m.preto, [0, 0, 0.0225], [1, 1, .5], o); esf(0.0024, new THREE.MeshBasicMaterial({ color: 0xffffff }), [-0.004, 0.0055, 0.0258], null, o); olhos.push(o);
    const pl = mesh(new THREE.SphereGeometry(0.0272, 32, 20, 0, Math.PI * 2, 0, Math.PI / 2), m.pele, [0, 0, 0], g); pl.scale.set(1, 1.05, .95); palp.push(pl); const pb = mesh(new THREE.SphereGeometry(0.0268, 32, 20, 0, Math.PI * 2, 0, 1.02), m.pele, [0, 0, 0], g); pb.rotation.x = Math.PI + .12; pb.scale.set(1, 1.02, .95);
    const c = new THREE.CatmullRomCurve3([[-0.024, -0.003, 0], [-0.008, 0.004, 0.005], [0.01, 0.004, 0.004], [0.025, -0.005, -0.006]].map(p => new THREE.Vector3(p[0] * s, p[1], p[2]))); const b = mesh(new THREE.TubeGeometry(c, 20, 0.0058, 10), m.cabelo, [s * 0.04, 0.153, 0.1], H); esf(.0058, m.cabelo, [-.024 * s, -.003, 0], null, b); esf(.0058, m.cabelo, [.025 * s, -.005, -.006], null, b); sob.push([b, s]); }
  // boca
  const sup = (x, y) => { let a = 0, b = .2; for (let i = 0; i < 22; i++) { const c = (a + b) / 2; cache.fcab(x, y, c) < 0 ? a = c : b = c; } return a; }; const BY = .032, BZ = sup(0, BY); const B = new THREE.Group(); B.position.set(0, BY, BZ); H.add(B); const ab = esf(0.02, m.boca, [0, 0, 0], [1, 1, .4], B), lg = esf(0.012, m.lingua, [0, 0, 0], [1, .5, .6], B), dt = esf(0.016, m.branco, [0, 0, 0], [1, .3, .4], B); let linha = null;
  const api = { H, boca(v, sorriso = .5) { const ab1 = v > .06; ab.visible = lg.visible = dt.visible = ab1; ab.scale.set(1.1 + v * .1 + sorriso * .3, .15 + v * 1.05, .5); lg.position.set(0, -.012 * v - .003, .003); lg.scale.set(1, .55 * v + .05, .5); dt.position.set(0, .0115 * v, .0042); dt.scale.set(1.05 + sorriso * .3, .2 + v * .2, .42);
      if (linha) { B.remove(linha); linha.geometry.dispose(); } const w = .027 + sorriso * .009, c = new THREE.CatmullRomCurve3([...Array(13)].map((_, i) => { const u = i / 6 - 1, x = u * w, y = -.004 + sorriso * .013 * u * u; return new THREE.Vector3(x, y, sup(x, BY + y) - BZ + .0002); })); linha = mesh(new THREE.TubeGeometry(c, 20, .0019, 8), m.boca, [0, 0, 0], B); linha.visible = !ab1; },
    rosto({ sobr = 0, tris = 0, olhar = [0, 0], pisca = 0, aberto = 0 } = {}) { sob.forEach(([b, s]) => { b.position.y = .153 + sobr * .016; b.rotation.z = s * -tris * .35; }); olhos.forEach(o => o.rotation.set(-olhar[1], olhar[0], 0)); palp.forEach(p => p.rotation.x = -.42 - aberto * .35 + pisca * 1.35); } };
  api.boca(0); api.rosto(); return api;
}

const tubo = (pts, m, pai, sx = 1, sz = 1) => { const o = mesh(new THREE.LatheGeometry(new THREE.SplineCurve([...pts].sort((a, b) => a[0] - b[0]).map(([y, r]) => new THREE.Vector2(r, y))).getPoints(36), 48), m, [0, 0, 0], pai); m.side = THREE.DoubleSide; o.scale.set(sx, 1, sz); return o; };
export function pessoa({ curl = .25 } = {}) {
  const m = mats(), G = () => new THREE.Group(), root = G(), pelvis = G(), spine = G(), chest = G(), neck = G(); pelvis.position.y = .95; chest.position.y = .2; neck.position.y = .36; root.add(pelvis); pelvis.add(spine); spine.add(chest); chest.add(neck);
  const j = { root, pelvis, spine, chest, neck };
  tubo([[-.17, .06], [-.12, .128], [-.06, .152], [0, .157], [.05, .15]], m.jeans, pelvis, 1.08, .8); // quadril
  if (!cache.tronco) { const f = (ax, y, z) => { const x = Math.abs(ax); let d = elip(x, y, z, [0, .22, 0], [.178, .32, .122]); d = smin(d, elip(x, y, z, [.05, .33, .02], [.14, .15, .115]), .08); d = smin(d, capsula(x, y, z, [.04, .455, -.012], [.185, .44, -.008], .07, .066), .07); d = smax(d, -(y + .07), .015); d = smax(d, -elip(x, y, z, [0, .585, .02], [.083, .06, .085]), .02); return d; }; cache.tronco = malha(f, [-.3, -.11, -.18], [.3, .58, .18], .0075); }
  mesh(cache.tronco, m.camisa, [0, 0, 0], spine);
  const C = cabeca(); C.H.position.y = .072; C.H.scale.setScalar(1.18); neck.add(C.H); j.head = C.H; const maos = {};
  for (const s of [1, -1]) { const k = s > 0 ? 'l' : 'r'; const sh = G(); sh.position.set(s * .205, .245, -.005); chest.add(sh); esf(.069, m.camisa, [0, 0, 0], [1, 1, 1], sh); tubo([[.0, .069], [-.06, .069], [-.13, .068], [-.175, .071]], m.camisa, sh);
    tubo([[-.1, .046], [-.2, .046], [-.3, .04]], m.pele, sh); const el = G(); el.position.y = -.3; sh.add(el); esf(.0405, m.pele, [0, 0, 0], null, el); tubo([[0, .0405], [-.05, .044], [-.12, .04], [-.2, .031], [-.262, .0262], [-.29, .0255]], m.pele, el, 1, .92); const wr = G(); wr.position.y = -.27; el.add(wr); const ms = [0, .25, 1].map(c => { const o = mao(s, c); wr.add(o); return [c, o]; }); maos[k] = ms; j[k + 'Sh'] = sh; j[k + 'El'] = el; j[k + 'Wr'] = wr;
    const hip = G(); hip.position.set(s * .088, -.06, 0); pelvis.add(hip); esf(.09, m.jeans, [0, -.01, 0], [.98, 1, 1], hip); tubo([[0, .09], [-.12, .085], [-.28, .069], [-.44, .061]], m.jeans, hip); const kn = G(); kn.position.y = -.44; hip.add(kn); esf(.061, m.jeans, [0, 0, 0], null, kn); tubo([[0, .061], [-.1, .063], [-.25, .057], [-.4, .058], [-.445, .062]], m.jeans, kn); const an = G(); an.position.y = -.45; kn.add(an);
    if (!cache.tenis) { cache.tenis = malha((x, y, z) => { let d = smin(elip(x, y, z, [0, -.03, .075], [.047, .036, .085]), elip(x, y, z, [0, -.012, -.005], [.043, .05, .052]), .05); return smax(d, -(y + .046), .008); }, [-.07, -.07, -.08], [.07, .06, .18], .005); cache.sola = malha((x, y, z) => smax(smin(elip(x, y, z, [0, -.046, .08], [.052, .1, .088]), elip(x, y, z, [0, -.046, .0], [.045, .1, .06]), .04), Math.abs(y + .046) - .012, .006), [-.07, -.07, -.09], [.07, -.02, .19], .005); }
    mesh(cache.tenis, m.tenis, [0, 0, 0], an); mesh(cache.sola, m.sola, [0, 0, 0], an); j[k + 'Hip'] = hip; j[k + 'Kn'] = kn; j[k + 'An'] = an; }
  sombra(root);
  const h = { root, j, setMouth: C.boca, rosto: C.rosto, maos(l, r) { for (const [k, v] of [['l', l], ['r', r]]) { const b = maos[k].reduce((a, c) => Math.abs(c[0] - v) < Math.abs(a[0] - v) ? c : a); maos[k].forEach(c => c[1].visible = c === b); } },
    setPose(p = {}) { for (const k of ['pelvis', 'spine', 'chest', 'neck', 'head', 'lSh', 'lEl', 'lWr', 'rSh', 'rEl', 'rWr', 'lHip', 'lKn', 'lAn', 'rHip', 'rKn', 'rAn']) { const v = p[k] || [0, 0, 0]; j[k].rotation.set(v[0], v[1], v[2], 'YXZ'); } pelvis.position.y = .957 + (p.drop || 0); } };
  h.maos(curl, curl); h.setPose({}); return h;
}
