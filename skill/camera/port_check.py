"""Is the camera port true to the engine? Runs the three.js engine's own camera code (port_check.mjs, read-only) and
this folder's Python on the same seeded random inputs and compares every frame, for every move and recipe.
    python port_check.py        prints PORT_OK or the moves that differ (exit 1)
The engine's axes are y up / z toward the lens; ours are Blender's. A point (x, y, z) there is (x, -z, y) here."""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cam_moves as M
import cam_shots as S

subprocess.run(["node", os.path.join(HERE, "port_check.mjs")], check=True)
ENG = json.load(open(os.path.join(HERE, "out", "_engine.json")))

b = lambda p: (p[0], -p[2], p[1])                      # an engine point in our axes
P = lambda u, i: b(((u[i] - 0.5) * 10, u[i + 1] * 2, (u[i + 2] - 0.5) * 10))
Sj = lambda u, i: M.Subj(P(u, i), 1.5 + u[(i + 3) % 12] * 0.6)
pth = lambda u: lambda f: b(((u[0] - 0.5) * 6 + (u[1] - 0.5) * 0.3 * f, u[2] * 0.5, (u[3] - 0.5) * 6 + (u[4] - 0.5) * 0.3 * f + 0.4 * math.sin(f / 17)))
pthU = lambda u: lambda t: b((u[0] * 2 + t * (u[1] - 0.5) * 4, 3 - 2.5 * t + 0.3 * math.sin(3 * t), u[2] * 2 + t * (u[3] - 0.5) * 4))
az = lambda u, i: u[i] * 360 - 180
el = lambda u, i: u[i] * 60 - 10
size = lambda u, i: ["wide", "full", "medium", 0.33][int(u[i] * 4)]
bx = lambda c, s: S.Box(b(c), (s[0], s[2], s[1]))      # an engine box (wide, tall, deep) in our order (wide, deep, tall)
eP = lambda u, i: ((u[i] - 0.5) * 10, u[i + 1] * 2, (u[i + 2] - 0.5) * 10)
box = lambda u, i: bx(eP(u, i), (0.3 + u[i + 3] * 3, 0.3 + u[i + 4] * 4, 0.3 + u[i + 5] * 3))
orb = lambda u, i: dict(P=P(u, i), az=az(u, i + 3), el=el(u, i + 4), fov=52, r=3 + u[i + 5] * 4, sx=(u[i] - 0.5) * 0.4, sy=0.2, roll=0.02)
sd = lambda u, i: 1 if u[i] > 0.5 else -1
pt = lambda p: M.Shot(p, b((0, 0, 0)), 0, 0)


def whip(u):
    a, c = M.whip_out(M.hold(P(u, 0), P(u, 3), 45, 0), 60), M.whip_in(M.hold(P(u, 6), P(u, 9), 52, 60), 60)
    return lambda f: a(f) if f < 60 else c(f)


def sph(u):
    c = P(u, 0); p = M.on_sph(az(u, 3), el(u, 4), 2 + u[5] * 5, c); s = M.sph_of(p, c)
    return lambda f: M.Shot(p, M.bez3(P(u, 6), P(u, 9), c, f / 131), s["az"] + s["el"] + s["r"], M.tw(1, [(0, 30, 4), (50, 90, -2)], f))


def raw_project(u):
    c = M.Shot(P(u, 0), P(u, 3), 35 + u[6] * 30); B = S.bounds(c, box(u, 6)); z = B.behind
    return lambda f: M.Shot(S.project(c, P(u, 9)), (0 if z else B.x0, 0 if z else B.y0, 0 if z else B.h), 0 if z else B.w, 1 if z else 0)


def run_kicks(u):
    legs = [M.Leg(0, M.hold(P(u, 0), P(u, 3), 45, 0), cut=True), M.Leg(30, M.hold(P(u, 6), P(u, 3), 52, 30)), M.Leg(70, M.move(orb(u, 2), dict(az=az(u, 9)), 70, 120), 30)]
    return M.kicks(lambda f: M.run(legs, f), [(50, 1.2), (53, -0.7)])


CASES = {
    "hold": lambda u: M.hold(P(u, 0), P(u, 3), 30 + u[6] * 30, 4, 0.002 + u[7] * 0.002, 0.05 * u[8], 0.006 if u[9] > 0.5 else 0),
    "move_r": lambda u: M.move(orb(u, 0), dict(az=az(u, 6), el=el(u, 7), r=2 + u[8] * 6, P=P(u, 9), sx=0.1, fov=45), 10, 70, 0.0015, 5),
    "move_k": lambda u: M.move(dict(P=P(u, 0), az=az(u, 3), el=el(u, 4), fov=50, H=1.8, k=0.4), dict(k=0.6, az=az(u, 5)), 12, 80),
    "move_follow": lambda u: M.move(orb(u, 0), {}, 10, 11, 0, 10, lambda g: M.head(pth(u)(g))),
    "line": lambda u: M.line(dict(pos=P(u, 0), look=P(u, 3), fov=40, roll=0.03), dict(pos=P(u, 6), look=P(u, 9), fov=55), 8, 90),
    "fly": lambda u: M.fly(M.orbit(orb(u, 0)), M.orbit(orb(u, 6)), b((u[3] * 20, 30, u[9] * 20)), 10, 110),
    "knot_path": lambda u: M.knot_path([dict(f=f, pos=P(u, j), look=P(u, j + 4), fov=40 + 5 * j) for j, f in enumerate([0, 40, 75, 131])]),
    "run_kicks": run_kicks, "whip": whip, "sph": sph,
    "creep": lambda u: M.creep(M.frame_on(Sj(u, 0), az(u, 4), el(u, 5), size(u, 6)), 6, 0.001 + u[7] * 0.003),
    "creep_face": lambda u: M.creep(M.frame_on(Sj(u, 0), az(u, 4), el(u, 5), "face"), 6),
    "punch": lambda u: M.punch(M.frame_on(Sj(u, 0), az(u, 4), el(u, 5), size(u, 6)), 5, 40, 30),
    "push_in": lambda u: M.push_in(Sj(u, 0), az(u, 4), el(u, 5), 10, 60),
    "pull_back": lambda u: M.pull_back(Sj(u, 0), az(u, 4), el(u, 5), 10, 60, "medium", "wide"),
    "orbit_move": lambda u: M.orbit_move(Sj(u, 0), az(u, 4), az(u, 5), el(u, 6), 10, 90, size(u, 7)),
    "crane": lambda u: M.crane(Sj(u, 0), az(u, 4), el(u, 5), el(u, 6), 10, 90),
    "aerial_drop": lambda u: M.aerial_drop(Sj(u, 0), az(u, 4), 10, 60),
    "ground": lambda u: M.ground(Sj(u, 0), az(u, 4), 3, size(u, 5)),
    "follow": lambda u: M.follow(pth(u), sd(u, 6), 0, size(u, 7)),
    "lead": lambda u: M.lead(pth(u), 0),
    "two_shot": lambda u: M.two_shot(Sj(u, 0), M.Subj(b((eP(u, 0)[0] + (u[4] - 0.5) * 4, eP(u, 0)[1], eP(u, 0)[2] + (u[5] - 0.5) * 4)), 1.7), 5),
    "over_shoulder": lambda u: M.over_shoulder(Sj(u, 0), Sj(u, 5), 5, sd(u, 9)),
    "fly_to": lambda u: M.fly_to(orb(u, 0), orb(u, 6), 10, 100),
    "object_follow": lambda u: M.object_follow(pth(u), az(u, 6), el(u, 7), 10, 90),
    "ride_beside": lambda u: M.ride_beside(pth(u), sd(u, 6), 2 + u[7] * 3, 0.4),
    "pan": lambda u: M.pan(P(u, 0), P(u, 3), P(u, 6), 10, 50),
    "zoom": lambda u: M.zoom(orb(u, 0), 38, 20, 60),
    "bank": lambda u: M.bank(M.push_in(Sj(u, 0), az(u, 4), el(u, 5), 10, 60), 0, 5, 20, 60),
    "calm": lambda u: M.calm(M.frame_on(Sj(u, 0), az(u, 4), el(u, 5)), 4),
    "mechanism_follow": lambda u: M.mechanism_follow(pthU(u), az(u, 6), el(u, 7), 10, 100),
    "pass_by": lambda u: M.pass_by(pth(u), 80, sd(u, 6)),
    "top_down": lambda u: M.top_down(M.Subj(P(u, 0), 8 + u[4] * 20), az(u, 5), 5),
    "tool_pov": lambda u: M.tool_pov(P(u, 0), P(u, 3), 10, 50),
    "macro": lambda u: M.macro(P(u, 0), az(u, 3), el(u, 4), 5),
    "fact_prop": lambda u: M.fact_prop(P(u, 0), Sj(u, 4), sd(u, 9), 5),
    "rack_focus": lambda u: (lambda fo: lambda f: pt(fo(f)))(M.rack_focus(20, 60, P(u, 0), P(u, 3))),
    "time_drift": lambda u: M.time_drift(P(u, 0), P(u, 3), 10, 110, sd(u, 9)),
    "4:fit": lambda u: (lambda s: lambda f: s)(S.fit(box(u, 0), dict(az=az(u, 6), el=u[7] * 100 - 40, k=0.15 + u[8] * 0.65, sides=u[9] > 0.8))),
    "4:fit_cy": lambda u: (lambda s: lambda f: s)(S.fit(box(u, 0), dict(az=az(u, 6), el=u[7] * 60 - 20, k=0.2 + u[8] * 0.3, cy=u[9] * 0.6 - 0.4, fov=40 + u[10] * 20, wmax=0.7))),
    "4:raw_project": raw_project,
    "4:under_look": lambda u: S.under_look(bx(eP(u, 0), (3, 3, 20)), az(u, 3), 0, 90).s,
    "4:follow_down": lambda u: S.follow_down(lambda f: b((u[0] * 3, 60 - 0.5 * f, u[1] * 3)), (1, 1, 2.5), 0, 100).s,
    "4:back_out": lambda u: S.back_out(pth(u), 0, 100).s,
    "4:over_shoulder_wall": lambda u: S.over_shoulder_wall(P(u, 0), bx((eP(u, 3)[0], 1.6, eP(u, 3)[2]), (2.4, 1.6, 0.1)), 0, 90, side=sd(u, 9)).s,
    "4:push_face": lambda u: S.push_face(P(u, 0), 0, 90).s,
    "4:floor_lens": lambda u: S.floor_lens(lambda f: (pth(u)(f)[0], pth(u)(f)[1], 0.4), (0.6, 0.6, 0.8), 0, 130, 100).s,
    "4:crane_up": lambda u: S.crane_up(box(u, 0), bx((eP(u, 6)[0], 0.5, eP(u, 6)[2] - 30), (40, 1, 30)), 0, 100).s,
    "4:macro_pull": lambda u: S.macro_pull(bx(eP(u, 0), (0.3, 0.25, 0.3)), P(u, 4), 0, 90).s,
    "4:macro_pull_focus": lambda u: (lambda r: lambda f: pt(r.focus(f)))(S.macro_pull(bx(eP(u, 0), (0.3, 0.25, 0.3)), P(u, 4), 0, 90)),
    "4:side_section": lambda u: S.side_section(box(u, 0), 0, 120).s,
    "4:keep_whole": lambda u: S.keep_whole(lambda f: bx(eP(u, 0), (1 + 0.1 * f, 0.4, 1 + 0.1 * f)), 0, 100).s,
    "4:take": lambda u: (lambda legs: lambda f: M.run(legs, f))(S.legs(S.push_face(P(u, 0), 0, 50), S.back_out(pth(u), 50, 132))),
}

bad = []; missing = sorted(set(ENG) ^ set(CASES))
for name, trials in ENG.items():
    if name not in CASES: continue
    worst, at = 0.0, None
    for t in trials:
        fn = CASES[name](t["u"])
        for row in t["o"]:
            f = row[0]; s = fn(f); raw = "raw_" in name
            ours = [*(s.pos if raw else (s.pos[0], s.pos[2], -s.pos[1])), *(s.look if raw else (s.look[0], s.look[2], -s.look[1])), s.fov, s.roll]
            for i, (x, y) in enumerate(zip(ours, row[1:])):
                e = abs(x - y) / max(1.0, abs(y))
                if e > worst: worst, at = e, (f, "pos pos pos look look look fov roll".split()[i], x, y)
    print(f"{'ok ' if worst < 1e-6 else 'BAD'} {name:22s} worst {worst:.1e}" + ("" if worst < 1e-6 else f"  at frame {at[0]} {at[1]}: ours {at[2]:.6f}, engine {at[3]:.6f}"))
    if worst >= 1e-6: bad.append(name)
if missing: print("NOT IN BOTH:", missing)
print("PORT_OK %d moves and recipes equal the engine on every frame" % len(ENG) if not bad and not missing else "PORT_FAIL " + ", ".join(bad + missing))
sys.exit(1 if bad or missing else 0)
