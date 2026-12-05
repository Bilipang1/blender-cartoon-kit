// RESOURCE PACK textures (2026-12-04, user: "we need more textures not just them"). NEW hand-painted painters in the
// SAME drawn style as the approved engine set (cartoon-short/src/engine/paint.ts HD painters): flat clean colour in big
// shapes, a soft value change per element, a lighter lip where the light hits, crisp dark joints, drawn marks, no photo
// grain. Every texture tiles seamlessly. Colours are parameters (retint per film). The engine file is NOT edited:
// its private helpers are copied below. Bundled by export.mjs with the engine's exported painters.
import { ctex, jit } from "../../../../cartoon-short/src/engine/paint";

type R = () => number; type G = CanvasRenderingContext2D;
const U = (r: R, a: number, b: number) => a + (b - a) * r();
const TAU = Math.PI * 2;
const pick = <T,>(r: R, a: T[]) => a[Math.floor(r() * a.length) % a.length];
const wrap2 = (W: number, H: number, x: number, y: number, rad: number, fn: (x: number, y: number) => void) => {
  for (const ox of [0, -W, W]) for (const oy of [0, -H, H]) {
    const X = x + ox, Y = y + oy;
    if (X + rad > 0 && X - rad < W && Y + rad > 0 && Y - rad < H) fn(X, Y);
  }
};
const rr = (g: G, x: number, y: number, w: number, h: number, k: number) => {
  k = Math.max(0, Math.min(k, w / 2, h / 2)); g.beginPath(); g.moveTo(x + k, y);
  g.arcTo(x + w, y, x + w, y + h, k); g.arcTo(x + w, y + h, x, y + h, k); g.arcTo(x, y + h, x, y, k); g.arcTo(x, y, x + w, y, k); g.closePath();
};
const blotch = (g: G, x: number, y: number, rad: number, sx: number, rgb: string, a: number) => {
  g.save(); g.translate(x, y); g.scale(sx, 1); const gr = g.createRadialGradient(0, 0, 0, 0, 0, rad);
  gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(1, `rgba(${rgb},0)`); g.fillStyle = gr; g.fillRect(-rad, -rad, rad * 2, rad * 2); g.restore();
};
const drift = (g: G, r: R, S: number, n: number, light: string, dark: string, a: number) => {
  for (let i = 0; i < n; i++) {
    const x = U(r, 0, S), y = U(r, 0, S), rad = U(r, S * 0.08, S * 0.2), l = r() < 0.45, sx = U(r, 0.8, 1.5);
    wrap2(S, S, x, y, rad * 1.5, (xx, yy) => blotch(g, xx, yy, rad, sx, l ? light : dark, a));
  }
};
const crack = (g: G, r: R, S: number, col: string, lw: number, steps = 6, len = [25, 60]) => {
  let x = U(r, 0, S), y = U(r, 0, S), a = U(r, 0, TAU); const pts: number[][] = [[x, y]];
  for (let i = 0; i < steps; i++) { a += U(r, -0.7, 0.7); const d = U(r, len[0], len[1]); x += Math.cos(a) * d; y += Math.sin(a) * d; pts.push([x, y]); }
  g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = "round"; g.lineCap = "round";
  for (const ox of [0, -S, S]) for (const oy of [0, -S, S]) { g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px + ox, py + oy) : g.moveTo(px + ox, py + oy))); g.stroke(); }
};
const nail = (g: G, x: number, y: number, rad: number, col = "#3a2212") => {
  g.fillStyle = col; g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fill();
  g.fillStyle = "rgba(255,240,215,0.55)"; g.beginPath(); g.arc(x - rad * 0.32, y - rad * 0.32, rad * 0.36, 0, TAU); g.fill();
};
const hex2 = (h: string) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const dim = (h: string, k: number) => { const [a, b, c] = hex2(h); const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k))).toString(16).padStart(2, "0"); return "#" + f(a) + f(b) + f(c); };
/** a drawn pebble / stone: jittered round blob, its own tone, a lit top-left lip, a dark rim + a shadow under it */
const stone = (g: G, r: R, x: number, y: number, rad: number, col: string, rim: string, lit = 0.35) => {
  const n = 9, pts: number[][] = [];
  for (let i = 0; i < n; i++) { const a = (i / n) * TAU, k = rad * U(r, 0.78, 1.12); pts.push([x + Math.cos(a) * k, y + Math.sin(a) * k * 0.8]); }
  const path = (dx = 0, dy = 0) => { g.beginPath(); pts.forEach(([px, py], i) => { const q = pts[(i + 1) % n]; const mx = (px + q[0]) / 2 + dx, my = (py + q[1]) / 2 + dy; i ? g.quadraticCurveTo(px + dx, py + dy, mx, my) : g.moveTo(mx, my); }); g.closePath(); };
  g.fillStyle = "rgba(30,20,15,0.28)"; path(rad * 0.12, rad * 0.2); g.fill();
  g.fillStyle = col; path(); g.fill();
  g.save(); path(); g.clip(); blotch(g, x - rad * 0.35, y - rad * 0.35, rad * 0.8, 1.2, "255,248,230", lit); blotch(g, x + rad * 0.4, y + rad * 0.45, rad * 0.8, 1.2, "40,25,30", 0.25); g.restore();
  g.strokeStyle = rim; g.lineWidth = Math.max(1.5, rad * 0.09); path(); g.stroke();
};
const speck = (g: G, r: R, S: number, n: number, cols: string[], r0: number, r1: number) => {
  for (let i = 0; i < n; i++) { const x = r() * S, y = r() * S, rad = U(r, r0, r1); g.fillStyle = pick(r, cols); wrap2(S, S, x, y, rad, (X, Y) => { g.beginPath(); g.arc(X, Y, rad, 0, TAU); g.fill(); }); }
};

// ---------------- GROUND ----------------
/** dirt / earth path: 1024 px = 2 m. Warm base, soft patches, drawn pebbles in 3 sizes, dry cracks, dark specks. */
export const dirtHD = (key = "dirtHD", base = "#a8794e") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S);
  drift(g, r, S, 14, "255,228,180", "70,40,25", 0.18);
  for (let i = 0; i < 9; i++) crack(g, r, S, dim(base, 0.62), 2.2, 5, [18, 40]);
  speck(g, r, S, 900, [dim(base, 0.7), dim(base, 0.78), dim(base, 1.15)], 1.2, 3);
  for (let i = 0; i < 160; i++) { const x = r() * S, y = r() * S, rad = U(r, 4, 11), c = jit(r, pick(r, ["#c9b08c", "#b89c78", "#9c8466", "#d8c3a0"]), 0.1); wrap2(S, S, x, y, rad * 1.3, (X, Y) => stone(g, r, X, Y, rad, c, dim(base, 0.45))); }
  for (let i = 0; i < 26; i++) { const x = r() * S, y = r() * S, rad = U(r, 13, 24), c = jit(r, pick(r, ["#c2ab88", "#a89276", "#d0bc98"]), 0.1); wrap2(S, S, x, y, rad * 1.3, (X, Y) => stone(g, r, X, Y, rad, c, dim(base, 0.4))); }
});
/** mud: dark wet earth with lighter wet shine patches (crisp rim), wheel/boot ruts, a few stones sunk in. */
export const mudHD = (key = "mudHD", base = "#6a4a30") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S);
  drift(g, r, S, 12, "160,120,80", "30,18,10", 0.25);
  for (let k = 0; k < 2; k++) { const y0 = U(r, 0, S); for (const oy of [0, -S, S]) { g.strokeStyle = dim(base, 0.6); g.lineWidth = 26; g.lineCap = "round"; g.beginPath(); g.moveTo(-20, y0 + oy); for (let x = 0; x <= S + 40; x += 80) g.lineTo(x, y0 + oy + Math.sin(x * 0.006 + k) * 22); g.stroke(); g.strokeStyle = dim(base, 1.22); g.lineWidth = 4; g.stroke(); } }
  const blob = (X: number, Y: number, rad: number, sx: number, n = 11) => { const pts: number[][] = []; for (let i = 0; i < n; i++) { const a = (i / n) * TAU, k = rad * U(r, 0.6, 1.15); pts.push([X + Math.cos(a) * k * sx, Y + Math.sin(a) * k]); } g.beginPath(); pts.forEach(([px, py], i) => { const q = pts[(i + 1) % n]; const mx = (px + q[0]) / 2, my = (py + q[1]) / 2; i ? g.quadraticCurveTo(px, py, mx, my) : g.moveTo(mx, my); }); g.closePath(); };
  for (let i = 0; i < 9; i++) { // wet patches: a darker soaked ring, a lighter wet centre that mirrors the sky, one pale glint stroke
    const x = r() * S, y = r() * S, rad = U(r, 40, 95), sx = U(r, 1.3, 2.4);
    wrap2(S, S, x, y, rad * sx * 1.2, (X, Y) => { g.fillStyle = dim(base, 0.7); blob(X, Y, rad * 1.12, sx); g.fill(); g.fillStyle = "#7d6a5e"; blob(X, Y, rad * 0.9, sx * 0.95); g.fill(); g.strokeStyle = "rgba(235,240,250,0.5)"; g.lineWidth = 4; g.lineCap = "round"; g.beginPath(); g.moveTo(X - rad * sx * 0.4, Y - rad * 0.25); g.lineTo(X + rad * sx * 0.1, Y - rad * 0.35); g.stroke(); });
  }
  for (let i = 0; i < 40; i++) { const x = r() * S, y = r() * S, rad = U(r, 4, 9); wrap2(S, S, x, y, rad * 1.3, (X, Y) => stone(g, r, X, Y, rad, jit(r, "#8e7a62", 0.12), dim(base, 0.45), 0.25)); }
});
/** sand: pale warm, soft wind ripples (paired light / dark curves), sparse pebbles + shell bits. */
export const sandHD = (key = "sandHD", base = "#e2c48e") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 12, "255,245,215", "150,110,60", 0.16);
  for (let i = 0; i < 46; i++) { const y = (i / 46) * S + U(r, -6, 6), ph = r() * 6, amp = U(r, 6, 14);
    for (const [c, dy, lw] of [[dim(base, 0.84), 0, 3], [dim(base, 1.1), 4, 2]] as [string, number, number][]) for (const oy of [0, -S, S]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); for (let x = 0; x <= S; x += 16) { const yy = y + dy + oy + Math.sin((x / S) * TAU * 3 + ph) * amp; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } }
  for (let i = 0; i < 30; i++) { const x = r() * S, y = r() * S, rad = U(r, 3, 7); wrap2(S, S, x, y, rad * 1.3, (X, Y) => stone(g, r, X, Y, rad, jit(r, "#cdb594", 0.1), dim(base, 0.55))); }
});
/** gravel / ballast: packed drawn stones, three sizes, gaps dark. */
export const gravelHD = (key = "gravelHD", base = "#5e5a55") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = dim(base, 0.55); g.fillRect(0, 0, S, S);
  const cols = ["#a49c90", "#8f877c", "#b8b0a2", "#7d766c", "#c2b59e"];
  for (const [n, a, b] of [[1400, 6, 10], [700, 10, 16], [160, 16, 24]] as number[][]) for (let i = 0; i < n; i++) { const x = r() * S, y = r() * S, rad = U(r, a, b); wrap2(S, S, x, y, rad * 1.3, (X, Y) => stone(g, r, X, Y, rad, jit(r, pick(r, cols), 0.12), dim(base, 0.4))); }
});
/** rock face: big faceted slabs, each split into a lit top facet and a shade facet, deep cracks between. */
export const rockHD = (key = "rockHD", base = "#8d8478") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = dim(base, 0.45); g.fillRect(0, 0, S, S);
  const n = 7; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const cx = (i + 0.5 + (j % 2) * 0.5) * (S / n) + U(r, -20, 20), cy = (j + 0.5) * (S / n) + U(r, -20, 20), w = S / n * U(r, 0.42, 0.52), h = S / n * U(r, 0.4, 0.5);
    const pts = [[-w, -h * 0.6], [-w * 0.3, -h], [w * 0.7, -h * 0.8], [w, h * 0.1], [w * 0.5, h], [-w * 0.6, h * 0.9], [-w * 1.05, h * 0.2]].map(([a, b]) => [a * U(r, 0.85, 1.1), b * U(r, 0.85, 1.1)]);
    const c = jit(r, base, 0.12, 4, 0.15);
    wrap2(S, S, cx, cy, w * 1.2, (X, Y) => {
      const poly = (k = 1, dx = 0, dy = 0) => { g.beginPath(); pts.forEach(([a, b], q) => (q ? g.lineTo(X + a * k + dx, Y + b * k + dy) : g.moveTo(X + a * k + dx, Y + b * k + dy))); g.closePath(); };
      g.fillStyle = dim(c, 0.72); poly(); g.fill();                                         // shade facet (whole slab)
      g.fillStyle = c; g.beginPath(); g.moveTo(X + pts[0][0], Y + pts[0][1]); g.lineTo(X + pts[1][0], Y + pts[1][1]); g.lineTo(X + pts[2][0], Y + pts[2][1]); g.lineTo(X + pts[3][0], Y + pts[3][1]); g.lineTo(X + w * 0.1, Y + h * 0.15); g.lineTo(X + pts[6][0], Y + pts[6][1]); g.closePath(); g.fill();
      g.strokeStyle = "rgba(255,245,225,0.45)"; g.lineWidth = 3; g.beginPath(); g.moveTo(X + pts[0][0], Y + pts[0][1]); g.lineTo(X + pts[1][0], Y + pts[1][1]); g.lineTo(X + pts[2][0], Y + pts[2][1]); g.stroke();
      g.strokeStyle = dim(base, 0.35); g.lineWidth = 4; poly(); g.stroke();
    });
  }
  for (let i = 0; i < 10; i++) crack(g, r, S, dim(base, 0.4), 2, 4, [15, 35]);
});
/** snow: blue-white with soft drift shadows, sparkle dots, a few footprint dents. */
export const snowHD = (key = "snowHD", base = "#f1f5fb") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 16, "255,255,255", "120,140,200", 0.22);
  for (let i = 0; i < 30; i++) { const x = r() * S, y = r() * S; wrap2(S, S, x, y, 40, (X, Y) => { g.strokeStyle = "rgba(140,160,215,0.35)"; g.lineWidth = 3; g.beginPath(); g.arc(X, Y, U(r, 20, 38), 0.3, 2.6); g.stroke(); }); }
  speck(g, r, S, 260, ["#ffffff", "#e0ecff"], 1, 2.2);
});
/** grass ground (top view): deep and light patches, dense drawn blade strokes, a few flowers. Retintable. */
export const meadowHD = (key = "meadowHD", base = "#5f9a3a") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 18, "210,240,140", "20,60,25", 0.26);
  g.lineCap = "round"; const cols = [dim(base, 0.72), dim(base, 0.85), dim(base, 1.18), dim(base, 1.32)];
  for (let i = 0; i < 9000; i++) { const x = r() * S, y = r() * S, l = U(r, 7, 16), lean = U(r, -5, 5); g.strokeStyle = pick(r, cols); g.lineWidth = U(r, 1.6, 2.8); wrap2(S, S, x, y, l, (X, Y) => { g.beginPath(); g.moveTo(X, Y); g.quadraticCurveTo(X + lean * 0.3, Y - l * 0.6, X + lean, Y - l); g.stroke(); }); }
  speck(g, r, S, 40, ["#fff6c8", "#ffd84a", "#f4a8c8"], 2.5, 4);
});

// ---------------- WALLS ----------------
/** brick, running bond: 1024 px = 1.6 m. Per-brick tone, lit top lip, dark mortar, chips + soot (old = more). */
export const brickHD = (key = "brickHD", base = "#b0553a", mortar = "#5a3a2c", old = false) => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, BW = 128, BH = 52, J = 9; g.fillStyle = mortar; g.fillRect(0, 0, S, S);
  for (let y = 0; y < S / BH + 1; y++) for (let x = -1; x < S / BW + 1; x++) {
    const X = x * BW + (y % 2) * BW / 2 + J / 2, Y = y * BH + J / 2, W = BW - J, H = BH - J, c = jit(r, base, old ? 0.16 : 0.1, 5, 0.16);
    for (const ox of [0, -S, S]) { if (X + ox > S || X + ox + W < 0) continue; rr(g, X + ox, Y, W, H, 5); g.fillStyle = c; g.fill();
      g.fillStyle = "rgba(255,225,195,0.22)"; g.fillRect(X + ox + 3, Y + 1, W - 6, 5); g.fillStyle = "rgba(40,15,10,0.22)"; g.fillRect(X + ox + 3, Y + H - 6, W - 6, 5);
      if (r() < (old ? 0.35 : 0.12)) { g.fillStyle = dim(c, 0.6); g.beginPath(); const cx = X + ox + U(r, 8, W - 8), cy = Y + (r() < 0.5 ? 2 : H - 2); g.arc(cx, cy, U(r, 5, 12), 0, TAU); g.fill(); } }
  }
  if (old) { drift(g, r, S, 10, "70,45,35", "25,15,15", 0.3); for (let i = 0; i < 6; i++) crack(g, r, S, "rgba(35,20,15,0.8)", 2.2); }
});
/** sandbag wall: rows of stuffed bags laid header-on, each a rounded pillow with its own tone, a tied seam, a fold
 *  line and dark gaps. 1024 px = 1.2 m (two bags across). */
export const sandbagHD = (key = "sandbagHD", base = "#c9b285") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, BW = 512, BH = 170; g.fillStyle = dim(base, 0.4); g.fillRect(0, 0, S, S);
  for (let y = 0; y < S / BH + 1; y++) for (let x = -1; x < 3; x++) {
    const X = x * BW + (y % 2) * BW / 2 + 8, Y = y * BH + 8, W = BW - 16, H = BH - 16, c = jit(r, base, 0.1, 6, 0.18);
    for (const ox of [0, -S, S]) { const xx = X + ox; if (xx > S || xx + W < 0) continue;
      rr(g, xx, Y, W, H, 60); g.fillStyle = c; g.fill();
      g.save(); rr(g, xx, Y, W, H, 60); g.clip(); blotch(g, xx + W * 0.4, Y + H * 0.3, W * 0.45, 1.4, "255,245,220", 0.3); blotch(g, xx + W * 0.55, Y + H * 0.95, W * 0.5, 1.6, "60,40,20", 0.35);
      g.strokeStyle = "rgba(90,70,40,0.25)"; g.lineWidth = 1.5; for (let k = 0; k < 40; k++) { const yy = Y + (k / 40) * H; g.beginPath(); g.moveTo(xx, yy); g.lineTo(xx + W, yy + U(r, -2, 2)); g.stroke(); }
      g.strokeStyle = dim(c, 0.7); g.lineWidth = 3; g.beginPath(); g.moveTo(xx + W * U(r, 0.25, 0.4), Y + 10); g.quadraticCurveTo(xx + W * 0.5, Y + H * 0.55, xx + W * U(r, 0.6, 0.75), Y + H - 10); g.stroke(); g.restore();
      g.strokeStyle = dim(base, 0.35); g.lineWidth = 4; rr(g, xx, Y, W, H, 60); g.stroke();
      g.strokeStyle = "#6e5a3a"; g.lineWidth = 3; g.setLineDash([8, 7]); g.beginPath(); g.moveTo(xx + W - 40, Y + 18); g.lineTo(xx + W - 40, Y + H - 18); g.stroke(); g.setLineDash([]); }
  }
});
/** log / timber revetment wall (trench sides, forts): horizontal logs, round shading, bark streaks, ends cut. */
export const logsHD = (key = "logsHD", base = "#7a5636") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, LH = 128; g.fillStyle = dim(base, 0.35); g.fillRect(0, 0, S, S);
  for (let y = 0; y < S / LH; y++) { const Y = y * LH + 4, H = LH - 8, c = jit(r, base, 0.1, 4, 0.15);
    const gr = g.createLinearGradient(0, Y, 0, Y + H); gr.addColorStop(0, dim(c, 1.25)); gr.addColorStop(0.35, c); gr.addColorStop(1, dim(c, 0.6)); g.fillStyle = gr; rr(g, 0, Y, S, H, H / 2); g.fill();
    g.strokeStyle = dim(c, 0.55); g.lineWidth = 2.5; for (let k = 0; k < 14; k++) { const yy = Y + U(r, 10, H - 10), x0 = r() * S, l = U(r, 80, 260); for (const ox of [0, -S]) { g.beginPath(); g.moveTo(x0 + ox, yy); g.lineTo(x0 + ox + l, yy + U(r, -3, 3)); g.stroke(); } }
    for (let k = 0; k < 3; k++) { const x = r() * S; wrap2(S, S, x, Y + H / 2, 20, (X, Yy) => { g.fillStyle = dim(c, 0.5); g.beginPath(); g.ellipse(X, Yy, 9, 6, 0, 0, TAU); g.fill(); }); }
    g.strokeStyle = dim(base, 0.3); g.lineWidth = 4; rr(g, 0, Y, S, H, H / 2); g.stroke(); }
});
/** bark (a trunk, a post): vertical ridges with lit edges and dark furrows. */
export const barkHD = (key = "barkHD", base = "#6b4a33") => ctex(key, 512, 1024, (g, r) => {
  const W = 512, H = 1024; g.fillStyle = dim(base, 0.5); g.fillRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) { const x = (i / 26) * W + U(r, -6, 6), w = U(r, 12, 24), c = jit(r, base, 0.12);
    for (const ox of [0, -W, W]) { g.fillStyle = c; g.beginPath(); g.moveTo(x + ox, 0); for (let y = 0; y <= H; y += 64) g.lineTo(x + ox + Math.sin(y * 0.01 + i) * 5, y); for (let y = H; y >= 0; y -= 64) g.lineTo(x + ox + w + Math.sin(y * 0.012 + i) * 5, y); g.fill();
      g.strokeStyle = "rgba(255,230,200,0.3)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x + ox + 2, 0); g.lineTo(x + ox + 2, H); g.stroke(); } }
  for (let i = 0; i < 40; i++) { g.strokeStyle = dim(base, 0.4); g.lineWidth = 2; const x = r() * W, y = r() * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x + U(r, -8, 8), y + U(r, 10, 30)); g.stroke(); }
});

// ---------------- WOOD ----------------
/** retintable planks (the approved planksHD is fixed brown): boards, gaps, grain strokes, knots, nails. 1024 = 1 m. */
export const boardsHD = (key = "boardsHD", base = "#9a6a42", boards = 5) => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, BH = S / boards; g.fillStyle = dim(base, 0.3); g.fillRect(0, 0, S, S);
  for (let y = 0; y < boards; y++) { let x = -U(r, 0, 300); while (x < S) { const L = U(r, 380, 900), c = jit(r, base, 0.09, 4, 0.12), Y = y * BH + 4, H = BH - 8;
    for (const ox of [0, -S, S]) { const X = x + ox; if (X > S || X + L < 0) continue; g.fillStyle = c; g.fillRect(X + 3, Y, L - 6, H);
      g.fillStyle = "rgba(255,235,205,0.22)"; g.fillRect(X + 3, Y, L - 6, 5); g.fillStyle = "rgba(40,20,10,0.25)"; g.fillRect(X + 3, Y + H - 5, L - 6, 5);
      g.strokeStyle = dim(c, 0.78); g.lineWidth = 2; for (let k = 0; k < 7; k++) { const yy = Y + U(r, 8, H - 8); g.beginPath(); g.moveTo(X + U(r, 5, 60), yy); g.bezierCurveTo(X + L * 0.3, yy + U(r, -4, 4), X + L * 0.6, yy + U(r, -4, 4), X + L - U(r, 5, 80), yy + U(r, -3, 3)); g.stroke(); }
      if (r() < 0.4) { const kx = X + U(r, 40, L - 40), ky = Y + U(r, 15, H - 15); g.fillStyle = dim(c, 0.65); g.beginPath(); g.ellipse(kx, ky, 12, 6, 0, 0, TAU); g.fill(); g.strokeStyle = dim(c, 0.82); g.beginPath(); g.ellipse(kx, ky, 20, 10, 0, 0, TAU); g.stroke(); }
      for (const nx of [X + 18, X + L - 18]) for (const ny of [Y + H * 0.28, Y + H * 0.72]) nail(g, nx, ny, 4.5); }
    x += L; } }
});
/** an army crate side: olive painted planks, chipped paint showing wood, a stencilled word (real text), rope-handle
 *  marks. 1024 px = one crate face. */
export const crateHD = (key = "crateHD", base = "#5f6e3a", word = "AMMUNITION", sub = ".303 BALL  1000 RDS") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, B = 4, BH = S / B; g.fillStyle = dim(base, 0.35); g.fillRect(0, 0, S, S);
  for (let y = 0; y < B; y++) { const Y = y * BH + 5, H = BH - 10, c = jit(r, base, 0.06, 3, 0.1); g.fillStyle = c; g.fillRect(0, Y, S, H);
    g.fillStyle = "rgba(255,250,220,0.18)"; g.fillRect(0, Y, S, 6); g.fillStyle = "rgba(20,20,10,0.25)"; g.fillRect(0, Y + H - 6, S, 6);
    for (let k = 0; k < 6; k++) { g.strokeStyle = dim(c, 0.85); g.lineWidth = 2; const yy = Y + U(r, 10, H - 10); g.beginPath(); g.moveTo(0, yy); g.lineTo(S, yy + U(r, -4, 4)); g.stroke(); }
    for (let k = 0; k < 5; k++) { const cx = U(r, 20, S - 20), cy = Y + (r() < 0.5 ? U(r, 4, 20) : H - U(r, 4, 20)); g.fillStyle = "#a07a4e"; g.beginPath(); g.ellipse(cx, cy, U(r, 8, 26), U(r, 4, 9), 0, 0, TAU); g.fill(); } }
  g.fillStyle = dim(base, 0.55); g.fillRect(0, 0, 60, S); g.fillRect(S - 60, 0, 60, S);
  for (const x of [30, S - 30]) for (let y = 50; y < S; y += 128) nail(g, x, y, 6);
  g.fillStyle = "rgba(240,232,200,0.9)"; g.textAlign = "center"; g.font = "bold 118px Impact, 'Arial Black', sans-serif"; g.fillText(word, S / 2, S * 0.47, S * 0.8);
  g.font = "bold 62px Impact, 'Arial Black', sans-serif"; g.fillText(sub, S / 2, S * 0.62, S * 0.75);
  for (let i = 0; i < 260; i++) { g.fillStyle = dim(base, 0.95); g.beginPath(); g.arc(U(r, 100, S - 100), U(r, S * 0.32, S * 0.66), U(r, 2, 6), 0, TAU); g.fill(); } // worn stencil
});
/** trench duckboard: slats across two rails, dark mud showing in the gaps. 1024 = 1 m. */
export const duckboardHD = (key = "duckboardHD", base = "#8d7150", mud = "#4a3322") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = mud; g.fillRect(0, 0, S, S); drift(g, r, S, 8, "140,100,70", "15,8,5", 0.3);
  for (const x of [180, 844]) { g.fillStyle = dim(base, 0.7); g.fillRect(x - 34, 0, 68, S); }
  const n = 10, P = S / n; for (let i = 0; i < n; i++) { const Y = i * P + 18, H = P - 36, c = jit(r, base, 0.12, 4, 0.15); rr(g, 30, Y, S - 60, H, 6); g.fillStyle = c; g.fill();
    g.fillStyle = "rgba(255,235,200,0.25)"; g.fillRect(36, Y, S - 72, 5); blotch(g, U(r, 100, 900), Y + H / 2, 120, 2, "60,40,25", 0.35);
    g.strokeStyle = dim(c, 0.7); g.lineWidth = 2; for (let k = 0; k < 3; k++) { const yy = Y + U(r, 8, H - 8); g.beginPath(); g.moveTo(40, yy); g.lineTo(S - 40, yy + U(r, -3, 3)); g.stroke(); }
    for (const x of [180, 844]) nail(g, x, Y + H / 2, 5); g.strokeStyle = dim(base, 0.4); g.lineWidth = 3; rr(g, 30, Y, S - 60, H, 6); g.stroke(); }
});

// ---------------- METAL ----------------
/** riveted iron plate (a gun shield, a tank, a boiler): big plates, rivet rows, lit top edge, worn bright edges. */
export const rivetHD = (key = "rivetHD", base = "#4c5664") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, PW = 512, PH = 340; g.fillStyle = dim(base, 0.45); g.fillRect(0, 0, S, S);
  for (let y = 0; y < Math.ceil(S / PH); y++) for (let x = 0; x < 2; x++) { const X = x * PW + (y % 2) * PW / 2 + 4, Y = y * PH + 4, W = PW - 8, H = PH - 8, c = jit(r, base, 0.05, 2, 0.08);
    for (const ox of [0, -S, S]) { const xx = X + ox; if (xx > S || xx + W < 0) continue; g.fillStyle = c; g.fillRect(xx, Y, W, H);
      blotch(g, xx + W * 0.3, Y + H * 0.3, W * 0.4, 1.5, "255,255,255", 0.08); g.fillStyle = "rgba(230,240,255,0.3)"; g.fillRect(xx, Y, W, 4); g.fillRect(xx, Y, 4, H); g.fillStyle = "rgba(0,0,10,0.25)"; g.fillRect(xx, Y + H - 4, W, 4);
      for (let k = 0; k < 10; k++) for (const ry of [Y + 18, Y + H - 18]) nail(g, xx + 22 + k * (W - 44) / 9, ry, 7, dim(base, 0.65));
      for (let k = 0; k < 6; k++) for (const rx of [xx + 18, xx + W - 18]) nail(g, rx, Y + 40 + k * (H - 80) / 5, 7, dim(base, 0.65)); }
  }
  for (let i = 0; i < 14; i++) { const x = r() * S, y = r() * S; g.strokeStyle = "rgba(220,230,240,0.35)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + U(r, -30, 30), y + U(r, -8, 8)); g.stroke(); }
});
/** rusted iron: base iron with orange-brown rust blooms, runs down from bolts, pitted specks. */
export const rustHD = (key = "rustHD", base = "#5a5f66") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 10, "200,210,220", "20,20,25", 0.12);
  for (let i = 0; i < 12; i++) { const x = r() * S, y = r() * S, rad = U(r, 45, 120), n = 14, pts: number[][] = [];
    for (let k = 0; k < n; k++) { const a = (k / n) * TAU, q = rad * U(r, 0.45, 1.1); pts.push([Math.cos(a) * q * 1.3, Math.sin(a) * q]); }
    wrap2(S, S, x, y, rad * 1.5, (X, Y) => { for (const [c, k] of [["#6e3518", 1.0], ["#9c4f22", 0.78], ["#c06a2e", 0.45]] as [string, number][]) { g.fillStyle = c; g.beginPath(); pts.forEach(([a, b], q) => (q ? g.lineTo(X + a * k, Y + b * k) : g.moveTo(X + a * k, Y + b * k))); g.closePath(); g.fill(); } });
  }
  for (let i = 0; i < 40; i++) { const x = r() * S, y = r() * S, l = U(r, 60, 220); const gr = g.createLinearGradient(0, y, 0, y + l); gr.addColorStop(0, "rgba(160,75,30,0.6)"); gr.addColorStop(1, "rgba(160,75,30,0)"); g.fillStyle = gr; wrap2(S, S, x, y + l / 2, l, (X, Y) => g.fillRect(X - 3, Y - l / 2, U(r, 4, 9), l)); }
  speck(g, r, S, 220, ["#3a2418", "#7a3d1c"], 1.2, 3);
});
/** corrugated tin roof / shed: vertical ribs (lit crest, shaded trough), nail rows, rust spots, an overlap seam. */
export const corrugHD = (key = "corrugHD", base = "#9aa4ab") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, P = 64; for (let x = 0; x < S; x += P) { const gr = g.createLinearGradient(x, 0, x + P, 0); gr.addColorStop(0, dim(base, 0.7)); gr.addColorStop(0.35, dim(base, 1.2)); gr.addColorStop(0.55, base); gr.addColorStop(1, dim(base, 0.62)); g.fillStyle = gr; g.fillRect(x, 0, P, S); }
  g.fillStyle = dim(base, 0.5); g.fillRect(0, 508, S, 8); for (const y of [40, 520, 984]) for (let x = P * 0.35; x < S; x += P * 2) nail(g, x, y, 5, "#3a3f44");
  for (let i = 0; i < 14; i++) { const x = r() * S, y = r() * S, rad = U(r, 20, 70); wrap2(S, S, x, y, rad * 1.5, (X, Y) => blotch(g, X, Y, rad, 0.7, "150,75,30", 0.5)); }
});
/** brass (a shell case sheet, a plate): warm gold, broad lit band, scratches, small dents. */
export const brassHD = (key = "brassHD", base = "#c99a3a") => ctex(key, 512, 512, (g, r) => {
  const S = 512; const gr = g.createLinearGradient(0, 0, S, 0); gr.addColorStop(0, dim(base, 0.75)); gr.addColorStop(0.3, dim(base, 1.25)); gr.addColorStop(0.5, base); gr.addColorStop(1, dim(base, 0.8)); g.fillStyle = gr; g.fillRect(0, 0, S, S);
  for (let i = 0; i < 60; i++) { g.strokeStyle = r() < 0.5 ? "rgba(255,240,190,0.35)" : "rgba(90,55,15,0.3)"; g.lineWidth = 1.2; const x = r() * S, y = r() * S; g.beginPath(); g.moveTo(x, y); g.lineTo(x + U(r, -40, 40), y + U(r, -6, 6)); g.stroke(); }
  for (let i = 0; i < 6; i++) blotch(g, r() * S, r() * S, U(r, 10, 22), 1.3, "90,55,15", 0.3);
});

// ---------------- CLOTH, LEATHER, STRAW ----------------
/** canvas / tarp / tent: woven cross-hatch, a sewn seam with stitches, soft fold shadows, a few stains. */
export const canvasHD = (key = "canvasHD", base = "#b39a68") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 10, "255,248,225", "80,60,35", 0.18);
  g.lineWidth = 1.4; for (let i = 0; i < S; i += 6) { g.strokeStyle = i % 12 ? "rgba(70,52,28,0.24)" : "rgba(255,250,230,0.22)"; g.beginPath(); g.moveTo(i, 0); g.lineTo(i, S); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(S, i); g.stroke(); }
  for (let i = 0; i < 7; i++) { const x = r() * S; const gr = g.createLinearGradient(x - 60, 0, x + 60, 0); gr.addColorStop(0, "rgba(60,45,25,0)"); gr.addColorStop(0.5, "rgba(60,45,25,0.28)"); gr.addColorStop(0.62, "rgba(255,245,220,0.25)"); gr.addColorStop(1, "rgba(255,245,220,0)"); g.fillStyle = gr; for (const ox of [0, -S, S]) g.fillRect(x - 60 + ox, 0, 120, S); }
  g.fillStyle = dim(base, 0.8); g.fillRect(0, 500, S, 24); g.strokeStyle = dim(base, 0.5); g.lineWidth = 3; g.setLineDash([12, 9]); for (const y of [503, 521]) { g.beginPath(); g.moveTo(0, y); g.lineTo(S, y); g.stroke(); } g.setLineDash([]);
  for (let i = 0; i < 5; i++) blotch(g, r() * S, r() * S, U(r, 30, 70), 1.4, "90,65,40", 0.25);
});
/** leather (straps, holsters, boots, saddles): rich brown, creases, worn lighter edges, a stitched border. */
export const leatherHD = (key = "leatherHD", base = "#7a4526") => ctex(key, 512, 512, (g, r) => {
  const S = 512; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 10, "230,170,120", "30,12,5", 0.25);
  for (let i = 0; i < 40; i++) { const x = r() * S, y = r() * S, l = U(r, 15, 50), a = U(r, -0.5, 0.5); g.strokeStyle = dim(base, 0.65); g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); g.strokeStyle = "rgba(255,210,170,0.25)"; g.beginPath(); g.moveTo(x, y + 2); g.lineTo(x + Math.cos(a) * l, y + 2 + Math.sin(a) * l); g.stroke(); }
  g.strokeStyle = "#e6c79a"; g.lineWidth = 3; g.setLineDash([10, 8]); for (const y of [24, S - 24]) { g.beginPath(); g.moveTo(0, y); g.lineTo(S, y); g.stroke(); } g.setLineDash([]);
  g.fillStyle = "rgba(255,200,150,0.2)"; g.fillRect(0, 0, S, 10); g.fillRect(0, S - 10, S, 10);
});
/** straw / hay: dense golden strokes in two directions, darker underneath. */
export const strawHD = (key = "strawHD", base = "#d8b25a") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = dim(base, 0.55); g.fillRect(0, 0, S, S); g.lineCap = "round";
  const cols = [dim(base, 0.75), base, dim(base, 1.15), dim(base, 1.3), "#f4e4a8"];
  for (let i = 0; i < 6000; i++) { const x = r() * S, y = r() * S, l = U(r, 30, 80), a = U(r, -0.35, 0.35) + (r() < 0.5 ? 0 : Math.PI / 2 * 0.25); g.strokeStyle = pick(r, cols); g.lineWidth = U(r, 1.5, 3); wrap2(S, S, x, y, l, (X, Y) => { g.beginPath(); g.moveTo(X, Y); g.lineTo(X + Math.cos(a) * l, Y + Math.sin(a) * l); g.stroke(); }); }
});
/** thatch roof: overlapping rows of straw bundles, each row's lower edge dark. 1024 = 1.5 m. */
export const thatchHD = (key = "thatchHD", base = "#b89552") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024, RH = 128; g.fillStyle = dim(base, 0.4); g.fillRect(0, 0, S, S); g.lineCap = "round";
  for (let y = -1; y < S / RH; y++) { const Y = y * RH; for (let i = 0; i < 900; i++) { const x = r() * S, yy = Y + U(r, 0, RH * 1.2), l = U(r, 40, RH * 1.3); g.strokeStyle = pick(r, [dim(base, 0.7), base, dim(base, 1.2), dim(base, 1.35)]); g.lineWidth = U(r, 2, 3.5); for (const ox of [0, -S, S]) { g.beginPath(); g.moveTo(x + ox, yy); g.lineTo(x + ox + U(r, -4, 4), yy + l); g.stroke(); } }
    g.fillStyle = "rgba(40,25,10,0.45)"; g.fillRect(0, Y + RH * 1.2 - 10, S, 12); }
});
/** a tree-stump / log end: growth rings, a crack, bark ring. One tile, not repeating. */
export const logEndHD = (key = "logEndHD", base = "#c89a64") => ctex(key, 512, 512, (g, r) => {
  const S = 512, c = S / 2; g.fillStyle = "#5a3b24"; g.beginPath(); g.arc(c, c, S * 0.49, 0, TAU); g.fill(); g.fillStyle = base; g.beginPath(); g.arc(c, c, S * 0.44, 0, TAU); g.fill();
  for (let k = 1; k < 12; k++) { g.strokeStyle = dim(base, 0.78); g.lineWidth = 2.5; g.beginPath(); for (let a = 0; a <= TAU + 0.01; a += 0.1) { const rad = k * S * 0.036 + Math.sin(a * 3 + k) * 2.5; const x = c + Math.cos(a) * rad, y = c + Math.sin(a) * rad; a ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
  g.strokeStyle = "#4a2c18"; g.lineWidth = 4; g.beginPath(); g.moveTo(c, c); g.lineTo(c + S * 0.3, c - S * 0.12); g.stroke();
});

/** solid timber (gun carriages, beams, handles, posts): one continuous grain, NO board gaps, long wavy grain strokes in
 *  2 shades, a lit streak, knots with rings, a few cracks along the grain. 1024 = 1 m along the grain (x). */
export const timberHD = (key = "timberHD", base = "#9a6438") => ctex(key, 1024, 1024, (g, r) => {
  const S = 1024; g.fillStyle = base; g.fillRect(0, 0, S, S); drift(g, r, S, 10, "255,220,170", "60,30,10", 0.18);
  g.lineCap = "round";
  for (let i = 0; i < 70; i++) { const y = r() * S, amp = U(r, 3, 9), ph = r() * TAU, c = r() < 0.7 ? dim(base, U(r, 0.68, 0.82)) : dim(base, 1.18), lw = U(r, 1.6, 3.4);
    for (const oy of [0, -S, S]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); for (let x = 0; x <= S; x += 32) { const yy = y + oy + Math.sin((x / S) * TAU * 2 + ph) * amp; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } }
  for (let i = 0; i < 4; i++) { const kx = r() * S, ky = r() * S; wrap2(S, S, kx, ky, 60, (X, Y) => { g.fillStyle = dim(base, 0.55); g.beginPath(); g.ellipse(X, Y, 16, 9, 0, 0, TAU); g.fill(); for (let k = 1; k < 4; k++) { g.strokeStyle = dim(base, 0.75); g.lineWidth = 2; g.beginPath(); g.ellipse(X, Y, 16 + k * 12, 9 + k * 6, 0, 0, TAU); g.stroke(); } }); }
  for (let i = 0; i < 6; i++) { const x = r() * S, y = r() * S, l = U(r, 80, 220); g.strokeStyle = dim(base, 0.45); g.lineWidth = 2.5; for (const ox of [0, -S]) { g.beginPath(); g.moveTo(x + ox, y); g.lineTo(x + ox + l, y + U(r, -4, 4)); g.stroke(); } }
});
