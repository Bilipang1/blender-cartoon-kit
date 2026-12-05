// The engine side of port_check.py: runs the three.js engine's own camera code (read-only, bundled into out/) on
// seeded random inputs and prints the results as JSON. Never run by hand: python port_check.py does it.
import { execSync } from "node:child_process";
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url)), eng = path.resolve(here, "../../../cartoon-short"), out = path.join(here, "out");
fs.mkdirSync(out, { recursive: true });
const rel = (p) => path.relative(out, path.join(eng, p)).replace(/\\/g, "/");
fs.writeFileSync(path.join(out, "_entry.ts"), `export * as C from "${rel("src/engine/camera")}";\nexport * as M from "${rel("src/engine/moves")}";\nexport * as S from "${rel("src/videos/_fast/shots")}";\n`);
execSync(`npx esbuild "${path.join(out, "_entry.ts")}" --bundle --platform=node --format=cjs --log-level=error --outfile="${path.join(out, "_engine.cjs")}"`, { cwd: eng, stdio: ["ignore", "ignore", "inherit"] });
const { C, M, S } = createRequire(import.meta.url)(path.join(out, "_engine.cjs"));

let seed = 20261122; const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const P = (u, i) => [(u[i] - 0.5) * 10, u[i + 1] * 2, (u[i + 2] - 0.5) * 10];
const Sj = (u, i) => ({ at: P(u, i), h: 1.5 + u[(i + 3) % 12] * 0.6 });
const pth = (u) => (f) => [(u[0] - 0.5) * 6 + (u[1] - 0.5) * 0.3 * f, u[2] * 0.5, (u[3] - 0.5) * 6 + (u[4] - 0.5) * 0.3 * f + 0.4 * Math.sin(f / 17)];
const pthU = (u) => (t) => [u[0] * 2 + t * (u[1] - 0.5) * 4, 3 - 2.5 * t + 0.3 * Math.sin(3 * t), u[2] * 2 + t * (u[3] - 0.5) * 4];
const az = (u, i) => u[i] * 360 - 180, el = (u, i) => u[i] * 60 - 10, size = (u, i) => ["wide", "full", "medium", 0.33][Math.floor(u[i] * 4)];
const box = (u, i) => ({ c: P(u, i), s: [0.3 + u[i + 3] * 3, 0.3 + u[i + 4] * 4, 0.3 + u[i + 5] * 3] });
const orb = (u, i) => ({ P: P(u, i), az: az(u, i + 3), el: el(u, i + 4), fov: 52, r: 3 + u[i + 5] * 4, sx: (u[i] - 0.5) * 0.4, sy: 0.2, roll: 0.02 });
const tl = (SHOTS, CAMS, x = {}) => C.timeline({ SHOTS: SHOTS.map(([id, a, b]) => ({ id, a, b, light: "day", place: "p" })), CAMS, WHIP_CUTS: {}, WHIPS: [], KICKS: [], YAW: {}, FLY_WIN: {}, DOF: [], ...x });
const hd = (s) => [s.at[0], s.at[1] + 0.86 * (s.h ?? 1.8), s.at[2]];
const pt = (p) => () => ({ pos: p, look: [0, 0, 0], fov: 0, roll: 0 });

const cases = {
  hold: (u) => C.hold(P(u, 0), P(u, 3), 30 + u[6] * 30, 4, 0.002 + u[7] * 0.002, 0.05 * u[8], u[9] > 0.5 ? 0.006 : 0),
  move_r: (u) => C.move(orb(u, 0), { az: az(u, 6), el: el(u, 7), r: 2 + u[8] * 6, P: P(u, 9), sx: 0.1, fov: 45 }, 10, 70, 0.0015, 5),
  move_k: (u) => C.move({ P: P(u, 0), az: az(u, 3), el: el(u, 4), fov: 50, H: 1.8, k: 0.4 }, { k: 0.6, az: az(u, 5) }, 12, 80),
  move_follow: (u) => C.move(orb(u, 0), {}, 10, 11, 0, 10, (g) => hd({ at: pth(u)(g) })),
  line: (u) => C.line({ pos: P(u, 0), look: P(u, 3), fov: 40, roll: 0.03 }, { pos: P(u, 6), look: P(u, 9), fov: 55 }, 8, 90),
  fly: (u) => C.fly(C.orbit(orb(u, 0)), C.orbit(orb(u, 6)), [u[3] * 20, 30, u[9] * 20], 10, 110),
  knot_path: (u) => C.knotPath([0, 40, 75, 131].map((f, j) => ({ f, pos: P(u, j), look: P(u, j + 4), fov: 40 + 5 * j }))),
  run_kicks: (u) => { const t = tl([[1, 0, 200]], { 1: [{ f: 0, cut: true, s: C.hold(P(u, 0), P(u, 3), 45, 0) }, { f: 30, s: C.hold(P(u, 6), P(u, 3), 52, 30) }, { f: 70, dur: 30, s: C.move(orb(u, 2), { az: az(u, 9) }, 70, 120) }] }, { KICKS: [[50 / 30, 1.2], [53 / 30, -0.7]] }); return (f) => t.camAt(1, f); },
  whip: (u) => { const t = tl([[1, 0, 60], [2, 60, 200]], { 1: [{ f: 0, cut: true, s: C.hold(P(u, 0), P(u, 3), 45, 0) }], 2: [{ f: 60, cut: true, s: C.hold(P(u, 6), P(u, 9), 52, 60) }] }, { WHIP_CUTS: { 2: [1, 60] } }); return (f) => t.camAt(f < 60 ? 1 : 2, f); },
  sph: (u) => { const c = P(u, 0), p = C.onSph(az(u, 3), el(u, 4), 2 + u[5] * 5, c), s = C.sphOf(p, c); return (f) => ({ pos: p, look: C.bez3(P(u, 6), P(u, 9), c, f / 131), fov: s.az + s.el + s.r, roll: C.tw(1, [[0, 30, 4], [50, 90, -2]], f) }); },
  creep: (u) => M.creep(M.frameOn(Sj(u, 0), az(u, 4), el(u, 5), size(u, 6)), 6, 0.001 + u[7] * 0.003),
  creep_face: (u) => M.creep(M.frameOn(Sj(u, 0), az(u, 4), el(u, 5), "face"), 6),
  punch: (u) => M.punch(M.frameOn(Sj(u, 0), az(u, 4), el(u, 5), size(u, 6)), 5, 40, 30),
  push_in: (u) => M.pushIn(Sj(u, 0), az(u, 4), el(u, 5), 10, 60),
  pull_back: (u) => M.pullBack(Sj(u, 0), az(u, 4), el(u, 5), 10, 60, "medium", "wide"),
  orbit_move: (u) => M.orbitMove(Sj(u, 0), az(u, 4), az(u, 5), el(u, 6), 10, 90, size(u, 7)),
  crane: (u) => M.crane(Sj(u, 0), az(u, 4), el(u, 5), el(u, 6), 10, 90),
  aerial_drop: (u) => M.aerialDrop(Sj(u, 0), az(u, 4), 10, 60),
  ground: (u) => M.ground(Sj(u, 0), az(u, 4), 3, size(u, 5)),
  follow: (u) => M.follow(pth(u), u[6] > 0.5 ? 1 : -1, 0, size(u, 7)),
  lead: (u) => M.lead(pth(u), 0),
  two_shot: (u) => M.twoShot(Sj(u, 0), { at: [P(u, 0)[0] + (u[4] - 0.5) * 4, P(u, 0)[1], P(u, 0)[2] + (u[5] - 0.5) * 4], h: 1.7 }, 5),
  over_shoulder: (u) => M.overShoulder(Sj(u, 0), Sj(u, 5), 5, u[9] > 0.5 ? 1 : -1),
  fly_to: (u) => M.flyTo(orb(u, 0), orb(u, 6), 10, 100),
  object_follow: (u) => M.objectFollow(pth(u), az(u, 6), el(u, 7), 10, 90),
  ride_beside: (u) => M.rideBeside(pth(u), u[6] > 0.5 ? 1 : -1, 2 + u[7] * 3, 0.4),
  pan: (u) => M.pan(P(u, 0), P(u, 3), P(u, 6), 10, 50),
  zoom: (u) => M.zoom(orb(u, 0), 38, 20, 60),
  bank: (u) => M.bank(M.pushIn(Sj(u, 0), az(u, 4), el(u, 5), 10, 60), 0, 5, 20, 60),
  calm: (u) => M.calm(M.frameOn(Sj(u, 0), az(u, 4), el(u, 5)), 4),
  mechanism_follow: (u) => M.mechanismFollow(pthU(u), az(u, 6), el(u, 7), 10, 100),
  pass_by: (u) => M.passBy(pth(u), 80, u[6] > 0.5 ? 1 : -1),
  top_down: (u) => M.topDown({ at: P(u, 0), h: 8 + u[4] * 20 }, az(u, 5), 5),
  tool_pov: (u) => M.toolPov(P(u, 0), P(u, 3), 10, 50),
  macro: (u) => M.macro(P(u, 0), az(u, 3), el(u, 4), 5),
  fact_prop: (u) => M.factProp(P(u, 0), Sj(u, 4), u[9] > 0.5 ? 1 : -1, 5),
  rack_focus: (u) => { const d = M.rackFocus(1, 20, 60, P(u, 0), P(u, 3)); return (f) => pt(d.focus(f))(); },
  time_drift: (u) => M.timeDrift(P(u, 0), P(u, 3), 10, 110, u[9] > 0.5 ? 1 : -1),
  // ---- the tall-frame recipes (measured every 4th frame: each frame is a solve)
  "4:fit": (u) => { const s = S.fit(box(u, 0), { az: az(u, 6), el: u[7] * 100 - 40, k: 0.15 + u[8] * 0.65, sides: u[9] > 0.8 }); return () => s; },
  "4:fit_cy": (u) => { const s = S.fit(box(u, 0), { az: az(u, 6), el: u[7] * 60 - 20, k: 0.2 + u[8] * 0.3, cy: u[9] * 0.6 - 0.4, fov: 40 + u[10] * 20, wmax: 0.7 }); return () => s; },
  "4:raw_project": (u) => { const c = { pos: P(u, 0), look: P(u, 3), fov: 35 + u[6] * 30 }, B = S.bounds(c, box(u, 6)); return () => ({ pos: S.project(c, P(u, 9)), look: [B.behind ? 0 : B.x0, B.behind ? 0 : B.y0, B.behind ? 0 : B.h], fov: B.behind ? 0 : B.w, roll: B.behind ? 1 : 0 }); },
  "4:under_look": (u) => S.underLook({ c: P(u, 0), s: [3, 3, 20] }, az(u, 3), 0, 90).s,
  "4:follow_down": (u) => S.followDown((f) => [u[0] * 3, 60 - 0.5 * f, u[1] * 3], [1, 2.5, 1], 0, 100).s,
  "4:back_out": (u) => S.backOut(pth(u), 0, 100).s,
  "4:over_shoulder_wall": (u) => S.overShoulder(P(u, 0), { c: [P(u, 3)[0], 1.6, P(u, 3)[2]], s: [2.4, 1.6, 0.1] }, 0, 90, { side: u[9] > 0.5 ? 1 : -1 }).s,
  "4:push_face": (u) => S.pushFace(P(u, 0), 0, 90).s,
  "4:floor_lens": (u) => S.floorLens((f) => { const p = pth(u)(f); return [p[0], 0.4, p[2]]; }, [0.6, 0.8, 0.6], 0, 130, 100).s,
  "4:crane_up": (u) => S.craneUp(box(u, 0), { c: [P(u, 6)[0], 0.5, P(u, 6)[2] - 30], s: [40, 1, 30] }, 0, 100).s,
  "4:macro_pull": (u) => S.macroPull({ c: P(u, 0), s: [0.3, 0.25, 0.3] }, P(u, 4), 0, 90).s,
  "4:macro_pull_focus": (u) => { const r = S.macroPull({ c: P(u, 0), s: [0.3, 0.25, 0.3] }, P(u, 4), 0, 90); return (f) => pt(r.focus(f))(); },
  "4:side_section": (u) => S.sideSection(box(u, 0), 0, 120).s,
  "4:keep_whole": (u) => S.keepWhole((f) => ({ c: P(u, 0), s: [1 + 0.1 * f, 0.4, 1 + 0.1 * f] }), 0, 100).s,
  "4:take": (u) => { const k = S.take(S.pushFace(P(u, 0), 0, 50), S.backOut(pth(u), 50, 132)), t = tl([[1, 0, 200]], { 1: k }); return (f) => t.camAt(1, f); },
};
const res = {};
for (const [name, mk] of Object.entries(cases)) {
  const step = name.startsWith("4:") ? 4 : 1; res[name] = [];
  for (let t = 0; t < 3; t++) {
    const u = Array.from({ length: 16 }, rnd), fn = mk(u), o = [];
    for (let f = 0; f < 132; f += step) { const s = fn(f); o.push([f, ...s.pos, ...s.look, s.fov ?? 40, s.roll ?? 0]); }
    res[name].push({ u, o });
  }
}
fs.writeFileSync(path.join(out, "_engine.json"), JSON.stringify(res));
console.log("ENGINE_OK " + Object.keys(res).length);
