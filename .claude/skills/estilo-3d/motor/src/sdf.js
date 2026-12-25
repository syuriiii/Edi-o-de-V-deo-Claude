// Malha orgânica contínua: SDF com união suave + surface nets
import * as THREE from 'three';
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
export const smax = (a, b, k) => -smin(-a, -b, k);
export const elip = (x, y, z, c, r) => { const px = (x - c[0]) / r[0], py = (y - c[1]) / r[1], pz = (z - c[2]) / r[2]; const k0 = Math.hypot(px, py, pz), k1 = Math.hypot(px / r[0], py / r[1], pz / r[2]); return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1; };
export const capsula = (x, y, z, a, b, ra, rb = ra) => { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2]; const h = Math.min(1, Math.max(0, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz))); return Math.hypot(px - bx * h, py - by * h, pz - bz * h) - (ra + (rb - ra) * h); };
export function malha(f, min, max, passo) {
  const n = [0, 1, 2].map(i => Math.ceil((max[i] - min[i]) / passo) + 1), [nx, ny, nz] = n, id = (i, j, k) => i + nx * (j + ny * k);
  const v = new Float32Array(nx * ny * nz); for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) v[id(i, j, k)] = f(min[0] + i * passo, min[1] + j * passo, min[2] + k * passo);
  const vi = new Int32Array(v.length).fill(-1), pos = [], ind = [];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let sx = 0, sy = 0, sz = 0, c = 0; const g = (a, b, d) => v[id(i + a, j + b, k + d)];
    const ar = (a0, b0, c0, a1, b1, c1) => { const p = g(a0, b0, c0), q = g(a1, b1, c1); if ((p < 0) !== (q < 0)) { const t = p / (p - q); sx += a0 + (a1 - a0) * t; sy += b0 + (b1 - b0) * t; sz += c0 + (c1 - c0) * t; c++; } };
    ar(0,0,0,1,0,0);ar(0,1,0,1,1,0);ar(0,0,1,1,0,1);ar(0,1,1,1,1,1);ar(0,0,0,0,1,0);ar(1,0,0,1,1,0);ar(0,0,1,0,1,1);ar(1,0,1,1,1,1);ar(0,0,0,0,0,1);ar(1,0,0,1,0,1);ar(0,1,0,0,1,1);ar(1,1,0,1,1,1);
    if (c) { vi[id(i, j, k)] = pos.length / 3; pos.push(min[0] + (i + sx / c) * passo, min[1] + (j + sy / c) * passo, min[2] + (k + sz / c) * passo); } }
  const quad = (a, b, c, d, inv) => inv ? ind.push(a, c, b, a, d, c) : ind.push(a, b, c, a, c, d);
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const p = v[id(i, j, k)] < 0;
    if (p !== v[id(i + 1, j, k)] < 0) quad(vi[id(i, j - 1, k - 1)], vi[id(i, j, k - 1)], vi[id(i, j, k)], vi[id(i, j - 1, k)], !p);
    if (p !== v[id(i, j + 1, k)] < 0) quad(vi[id(i - 1, j, k - 1)], vi[id(i - 1, j, k)], vi[id(i, j, k)], vi[id(i, j, k - 1)], !p);
    if (p !== v[id(i, j, k + 1)] < 0) quad(vi[id(i - 1, j - 1, k)], vi[id(i, j - 1, k)], vi[id(i, j, k)], vi[id(i - 1, j, k)], !p); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setIndex(ind);
  const nor = new Float32Array(pos.length), e = passo * 0.6; for (let q = 0; q < pos.length; q += 3) { const x = pos[q], y = pos[q + 1], z = pos[q + 2]; const a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), c = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(a, b, c) || 1; nor[q] = a / l; nor[q + 1] = b / l; nor[q + 2] = c / l; }
  G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); return G;
}
