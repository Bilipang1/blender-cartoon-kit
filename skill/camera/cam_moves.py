"""THE CAMERA MOVES: where the lens is and what it looks at on every frame. Plain Python, no Blender in here
(camera.py turns these into a Blender camera with keys).

Carried over from the approved three.js engine (cartoon-short/src/engine/camera.ts + moves.ts) with the same numbers;
port_check.py proves it against the engine's own code. Only the axes changed, to Blender's:
    x = screen right, y = away from the lens, z = up, metres.
    az = where the lens sits seen from the subject, degrees: 0 = in front (the -y side), 90 = from +x, 180 = behind.
    el = degrees above (+) or below (-) the subject.   fov = the lens angle top to bottom, degrees.   roll in radians.
A move is a function: frame (a whole number) -> Shot. A take chains moves with run() / Leg.

The rules built in (measured on the refs, CORE of the three.js skill): heads 35-45 % from the top, lens angle 52, a
character never nearer than 2.4 m (a framed face excepted), every hold creeps in 0.15-0.35 % a frame (0.6 % on a punch
word), moves ease in and out but never stop dead, two people 11-14 degrees apart from 4.5-5.5 m.

THE MOVES
  creep         a held framing that creeps in                    punch        a creep that jumps in on a punch word
  push_in       wide -> full on one subject                      pull_back    full -> wide: shows where he is
  orbit_move    round a standing subject, size kept              crane        up or down round a subject
  aerial_drop   from high above down onto a hero                 ground       a lens 0.3 m off the ground looking up
  follow        a walker from his front 3/4, whole body          lead         backing away in front of walkers
  two_shot      two people talking, the speaker toward the lens  over_shoulder  past A's shoulder onto B
  fly_to        a flight to a far place, hard brake              object_follow  a thrown / falling thing
  ride_beside   beside a projectile or vehicle                   pan          the lens stays, the look turns
  zoom          a real change of lens angle                      bank         a roll added to any move
  calm          a gag / reaction on a very slow creep            mechanism_follow  the look slides along a pipe / path
  pass_by       a low lens the subject rushes past               top_down     straight down on a route
  tool_pov      through a sight / scope, aiming in               macro        a small hero object big
  fact_prop     a fact prop near the lens, the subject behind (pair with rack_focus)
  time_drift    drifting along a growing line of things
  plus: hold, move, line, fly, knot_path (free paths), kicks (impact shake), whip_out / whip_in (a whip pan cut).
"""
import math
from math import sin, cos, tan, atan, atan2, asin, hypot, radians, degrees, exp, log, sqrt, ceil
from typing import NamedTuple, Callable


class Shot(NamedTuple):
    pos: tuple
    look: tuple
    fov: float = 40.0
    roll: float = 0.0


class Leg(NamedTuple):
    """one move of a take: it starts on frame f; cut = a hard cut, else it blends in from the move before over dur frames"""
    f: int
    s: Callable
    dur: int = 23
    cut: bool = False


class Subj(NamedTuple):
    """a standing person: feet at `at`, h metres tall"""
    at: tuple
    h: float = 1.8


def _S(s): return s if isinstance(s, Subj) else Subj(tuple(s))
def clamp01(x): return max(0.0, min(1.0, x))
def smooth(x): u = clamp01(x); return u * u * (3 - 2 * u)
def glide(u): x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10)        # the refs' camera ease
def ez(u): x = clamp01(u); return 0.6 * glide(x) + 0.4 * x                      # eased, but never a dead stop
def lerpc(a, b, k): return a + (b - a) * clamp01(k)
def L3(a, b, k): k = clamp01(k); return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _tanh(fov): return tan(radians(fov) / 2)
def az_of(dx, dy): return degrees(atan2(dx, -dy)) if dx or dy else 0.0          # the az-style angle of a direction on the ground


def heading(path, f, w):
    """the way a mover on path(f) is going (an az-style angle), from w frames either side. Once he has stopped it stays
    the way he was last going: without this a lens that follows him swings round the moment he stands still."""
    for g in range(int(f), int(f) - 300, -1):
        p, q = path(g - w), path(g + w)
        if abs(q[0] - p[0]) + abs(q[1] - p[1]) > 1e-6: return az_of(q[0] - p[0], q[1] - p[1])
    return 0.0
def _unit(dx, dy): d = hypot(dx, dy) or 1.0; return dx / d, dy / d, d
def _dir(az, el): a, e = radians(az), radians(el); return (sin(a) * cos(e), -cos(a) * cos(e), sin(e))      # subject -> lens
def _right(d): hl = hypot(d[0], d[1]) or 1.0; return (-d[1] / hl, d[0] / hl)                               # screen right, seen from the lens


def mix(a, b, k):
    """blend two framings so the picture grows at an even rate (the distance to b's look point moves on a log scale)"""
    dA, dB = math.dist(a.pos, b.look), math.dist(b.pos, b.look)
    s = k if abs(dA - dB) < 1e-6 else (dA - dA ** (1 - k) * dB ** k) / (dA - dB)
    return Shot(tuple(v + (b.pos[i] - v) * s for i, v in enumerate(a.pos)), tuple(v + (b.look[i] - v) * s for i, v in enumerate(a.look)),
                degrees(2 * atan(_tanh(a.fov) ** (1 - k) * _tanh(b.fov) ** k)), a.roll + (b.roll - a.roll) * k)


def run(legs, f):
    """a take at frame f: its moves in order, each blending in from where the one before left the lens"""
    cur = legs[0].s(f)
    for k in legs[1:]:
        if f < k.f: break
        cur = k.s(f) if k.cut else mix(cur, k.s(f), glide((f - k.f) / k.dur))
    return cur


def push_k(f, f0, rate, punch=0.0, n=30):
    x = max(0, f - f0); s = rate * x
    if punch > rate:
        for i in range(int(min(x, n))): s += (punch - rate) * max(0, min(1, (i + 0.5) / 8, (n - i - 0.5) / 8))
    return exp(-s)


def dolly(pos, look, k, fov=40.0, roll=0.0):
    return Shot(tuple(look[i] + (pos[i] - look[i]) * k for i in range(3)), tuple(look), fov, roll)


def hold(pos, look, fov, f0, rate=0.0025, roll=0.0, punch=0.0):
    """a typed framing that creeps in from f0"""
    return lambda f: dolly(pos, look, push_k(f, f0, rate, punch), fov, roll)


# ---------------- the framing solver ----------------
# The point P sits at screen (sx, sy) (-1..1, + = right / up), a subject H m tall fills k of the frame height, seen from
# (az, el). The lens stays level and frames up or down by sliding the picture (camera.py), with the look point 0.16 above
# the middle, so heads land where the refs put them.
FRAME_NDC = 0.16


def orbit(o):
    """o = dict(P, az, el, fov, r or (H, k), sx, sy, roll) -> Shot"""
    tv = _tanh(o["fov"]); th = tv * 9 / 16
    r = o.get("r")
    if r is None: r = (o.get("H") or 1.7) / (2 * (o.get("k") or 0.45) * tv)
    d = _dir(o["az"], o["el"]); R = _right(d); sx, sy, P = o.get("sx") or 0, o.get("sy") or 0, o["P"]
    return Shot((P[0] + d[0] * r, P[1] + d[1] * r, P[2] + d[2] * r),
                (P[0] - R[0] * sx * r * th, P[1] - R[1] * sx * r * th, P[2] - (sy - FRAME_NDC) * r * tv), o["fov"], o.get("roll") or 0)


def tw(v0, K, f):
    """a value easing through timed legs [(from, to, value), ...]"""
    for a, b, x in K: v0 = v0 + (x - v0) * ez((f - a) / (b - a))
    return v0


def move(A, B, g0, g1, push=0.0015, p0=None, follow=None):
    """framing A eases to framing B over [g0, g1], plus a slow push-in from p0; follow(f) makes P track a mover"""
    p0 = g0 if p0 is None else p0
    def s(f):
        u = ez((f - g0) / max(1, g1 - g0))
        L = lambda x, y: x if y is None else x + (y - x) * u
        P = follow(f - 3) if follow else tuple(L(A["P"][i], B["P"][i]) for i in range(3)) if B.get("P") is not None else A["P"]
        o = dict(P=P, az=L(A["az"], B.get("az")), el=L(A["el"], B.get("el")), fov=L(A["fov"], B.get("fov")),
                 sx=L(A.get("sx") or 0, B.get("sx")), sy=L(A.get("sy") or 0, B.get("sy")), roll=L(A.get("roll") or 0, B.get("roll")))
        grow = exp(push * max(0, f - p0))
        if A.get("r") is not None: o["r"] = L(A["r"], B.get("r")) / grow
        else: o["H"] = A.get("H"); o["k"] = L(A.get("k") or 0.45, B.get("k")) * grow
        return orbit(o)
    return s


def line(A, B, g0, g1, push=0.0012, p0=None):
    """a typed lens path: A = dict(pos, look, fov, roll) eases to B over [g0, g1], plus a slow push from p0"""
    p0 = g0 if p0 is None else p0
    def s(f):
        u = ez((f - g0) / max(1, g1 - g0))
        M = lambda x, y: x if y is None else tuple(x[i] + (y[i] - x[i]) * u for i in range(3))
        fov = A["fov"] + ((B["fov"] if B.get("fov") is not None else A["fov"]) - A["fov"]) * u
        return dolly(M(A["pos"], B.get("pos")), M(A["look"], B.get("look")), push_k(f, p0, push), fov, A.get("roll") or 0)
    return s


def fly(A, B, C, f0, f1, look_by=0.4):
    """the refs' flight to a far place (ref 13 railroad): ONE move A -> B, the path bending through C, the look on the
    destination early, a late speed peak and a hard brake"""
    def s(f):
        x = clamp01((f - f0) / (f1 - f0)); u = glide(x ** 1.2)
        dA, dB = math.dist(A.pos, B.look), math.dist(B.pos, B.look)
        t = u if abs(dA - dB) < 1e-6 else (dA - dA ** (1 - u) * dB ** u) / (dA - dB)
        return Shot(tuple((1 - t) ** 2 * A.pos[i] + 2 * (1 - t) * t * C[i] + t * t * B.pos[i] for i in range(3)), L3(A.look, B.look, smooth(x / look_by)),
                    degrees(2 * atan(_tanh(A.fov) ** (1 - u) * _tanh(B.fov) ** u)), lerpc(A.roll, B.roll, u))
    return s


def knot_path(K):
    """a free glide through timed knots [dict(f, pos, look, fov), ...]: the camera's own path, never an actor's stops"""
    def s(f):
        ff = max(K[0]["f"], min(K[-1]["f"], f)); i = 0
        while i < len(K) - 2 and ff > K[i + 1]["f"]: i += 1
        a, b = K[i], K[i + 1]; T = b["f"] - a["f"]; u = (ff - a["f"]) / T; u2, u3 = u * u, u * u * u
        def vel(j, key): return (0, 0, 0) if j in (0, len(K) - 1) else tuple((K[j + 1][key][c] - K[j - 1][key][c]) / (K[j + 1]["f"] - K[j - 1]["f"]) for c in range(3))
        def h(key):
            va, vb = vel(i, key), vel(i + 1, key)
            return tuple((2 * u3 - 3 * u2 + 1) * a[key][c] + (u3 - 2 * u2 + u) * T * va[c] + (-2 * u3 + 3 * u2) * b[key][c] + (u3 - u2) * T * vb[c] for c in range(3))
        return Shot(h("pos"), h("look"), lerpc(a["fov"], b["fov"], smooth(u)))
    return s


def on_sph(az, el, r, c): d = _dir(az, el); return (c[0] + d[0] * r, c[1] + d[1] * r, c[2] + d[2] * r)
def sph_of(p, c): d = (p[0] - c[0], p[1] - c[1], p[2] - c[2]); r = math.hypot(*d); return dict(az=az_of(d[0], d[1]), el=degrees(asin(d[2] / r)), r=r)
def bez3(a, c, b, t): return tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in range(3))


def _yaw_look(c, a):
    if not a: return c
    vx, vy = c.look[0] - c.pos[0], c.look[1] - c.pos[1]
    return c._replace(look=(c.pos[0] + vx * cos(a) + vy * sin(a), c.pos[1] - vx * sin(a) + vy * cos(a), c.look[2]))


def whip_out(m, W):
    """a whip pan cut on frame W, the leaving side: the look swings away, speeding up, over the 6 frames before the cut"""
    return lambda f: _yaw_look(m(f), 0.9 * ((min(f, W) - (W - 6)) / 6) ** 3 if W - 6 < f < W + 4 else 0)


def whip_in(m, W):
    """the arriving side of a whip pan cut on frame W: the look swings in and brakes over 7 frames"""
    return lambda f: _yaw_look(m(f), -0.8 * (1 - max(0, f - W) / 7) ** 3 if f < W + 7 else 0)


def kicks(m, K):
    """impact shake on a move: K = [(frame, gain), ...]; it flips sign every frame and dies over 7 frames"""
    def s(f):
        c = m(f); a = 0.0
        for f0, g in K:
            n = f - f0
            if 0 <= n < 7: a += g * (-1 if n % 2 else 1) * (1 - n / 7) ** 1.5
        if not a: return c
        d = (c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]); h = hypot(d[0], d[1]) or 1.0
        k = (3 / 640) * _tanh(c.fov) * math.hypot(*d) * a
        return c._replace(look=(c.look[0] + (d[1] / h) * k, c.look[1] - (d[0] / h) * k, c.look[2] + 0.6 * k), roll=c.roll + a * 0.004)
    return s


# ---------------- the move library ----------------
BAND = dict(fov=52, head_sy=0.2, min_r=2.4, creep=0.0025, punch=0.006, two_deg=12.5, two_min=4.5, two_max=5.5)
SIZE = dict(wide=0.22, full=0.45, medium=0.7, face=1.6)        # the part of the frame height a 1.8 m body fills
def _k(size): return size if isinstance(size, (int, float)) else SIZE[size]
def head(s): s = _S(s); return (s.at[0], s.at[1], s.at[2] + 0.86 * s.h)


def frame_on(s, az, el, size="full", fov=BAND["fov"]):
    """the framing of one person from (az, el): head at the band's height, body filling `size`, never nearer than 2.4 m"""
    s = _S(s); r = s.h / (2 * _k(size) * _tanh(fov))
    if size != "face": r = max(BAND["min_r"], r)
    return dict(P=head(s), az=az, el=el, fov=fov, r=r, sy=BAND["head_sy"])


def _lerp_o(A, B, u):
    return {**A, "az": A["az"] + (B["az"] - A["az"]) * u, "el": A["el"] + (B["el"] - A["el"]) * u, "r": exp(log(A["r"]) + (log(B["r"]) - log(A["r"])) * u),
            "P": tuple(A["P"][i] + (B["P"][i] - A["P"][i]) * u for i in range(3)), "fov": A["fov"] + (B["fov"] - A["fov"]) * u}


def creep(o, f0, rate=BAND["creep"]):
    return lambda f: orbit({**o, "r": o["r"] * exp(-rate * max(0, f - f0))})


def punch(o, f0, w, n=30):
    """creep, then 0.6 % a frame for n frames from the punch word's frame w"""
    def s(f):
        t = BAND["creep"] * max(0, f - f0)
        for i in range(int(min(max(0, f - w), n))): t += (BAND["punch"] - BAND["creep"]) * min(1, (i + 0.5) / 8, (n - i - 0.5) / 8)
        return orbit({**o, "r": o["r"] * exp(-t)})
    return s


def glide_to(A, B, g0, g1):
    """framing A -> framing B over [g0, g1], then a creep"""
    def s(f):
        o = _lerp_o(A, B, ez((f - g0) / max(1, g1 - g0)))
        return orbit({**o, "r": o["r"] * exp(-BAND["creep"] * max(0, f - g1))})
    return s


def push_in(s, az, el, g0, g1, frm="wide", to="full"): return glide_to(frame_on(s, az, el, frm), frame_on(s, az, el, to), g0, g1)
def pull_back(s, az, el, g0, g1, frm="full", to="wide"): return glide_to(frame_on(s, az, el, frm), frame_on(s, az, el, to), g0, g1)
def orbit_move(s, az0, az1, el, g0, g1, size="full"): return glide_to(frame_on(s, az0, el, size), frame_on(s, az1, el, size), g0, g1)
def crane(s, az, el0, el1, g0, g1, size="full"): return glide_to(frame_on(s, az, el0, size), frame_on(s, az, el1, size), g0, g1)
def aerial_drop(s, az, g0, g1, el0=55, el1=8): return glide_to(frame_on(s, az, el0, "wide"), frame_on(s, az, el1, "full"), g0, g1)


def ground(s, az, f0, size="full"):
    s = _S(s); o = frame_on(s, az, 0, size); lens_z = s.at[2] + 0.3
    return creep({**o, "el": degrees(asin(max(-1, min(1, (lens_z - o["P"][2]) / o["r"]))))}, f0)


def follow(path, side, f0, size="full", el=6, off=40):
    """follow a mover (path(f) = his feet) from his front 3/4: side +1 = his right, -1 = his left; the look trails 3 frames"""
    def s(f):
        return orbit({**frame_on(Subj(path(f)), heading(path, f, 8) + side * off, el, size), "P": head(path(f - 3))})
    return s


def lead(path, f0, size="full"): return follow(path, 1, f0, size, 4, 0)


def two_shot(A, B, f0, el=6):
    """A (the speaker, toward the lens) and B talking: lens 35-65 degrees off their line on A's side"""
    A, B = _S(A), _S(B); ux, uy, d = _unit(B.at[0] - A.at[0], B.at[1] - A.at[1]); axis = az_of(ux, uy)
    M = ((A.at[0] + B.at[0]) / 2, (A.at[1] + B.at[1]) / 2, A.at[2]); best = None
    for off in (55, 45, 65, 35):
        for sg in (1, -1):
            half = (d / 2) * sin(radians(off)); r = min(BAND["two_max"], max(BAND["two_min"], half / tan(radians(BAND["two_deg"] / 2))))
            if best is None and 11 <= degrees(2 * atan2(half, r)) <= 14:
                best = dict(P=head(Subj(M, max(A.h, B.h))), az=axis + 180 - sg * off, el=el, fov=BAND["fov"], r=r, sy=BAND["head_sy"])
    if best is None:
        print(f"two_shot: the two stand {d:.1f} m apart: no lens spot holds both in the tall frame (made for people 1-2.5 m apart); move them closer or use another move")
        best = dict(P=head(Subj(M)), az=axis + 125, el=el, fov=BAND["fov"], r=BAND["two_max"], sy=BAND["head_sy"])
    return creep(best, f0, 0.0018)


def over_shoulder(A, B, f0, side=1):
    """past A's shoulder onto B: the lens 1.2 m behind A and 0.4 m to the side, aimed at B's head"""
    A, B = _S(A), _S(B); ux, uy, _ = _unit(B.at[0] - A.at[0], B.at[1] - A.at[1]); hA, hB = head(A), head(B)
    pos = (hA[0] - ux * 1.2 - side * uy * 0.4, hA[1] - uy * 1.2 + side * ux * 0.4, hA[2] + 0.05)
    def s(f):
        k = exp(-0.0018 * max(0, f - f0))
        return Shot((hB[0] + (pos[0] - hB[0]) * k, hB[1] + (pos[1] - hB[1]) * k, pos[2]), hB, BAND["fov"], 0.0)
    return s


def fly_to(A, B, f0, f1, C=None):
    """a flight from framing A to framing B; the path bends through C (default: up over the midpoint)"""
    a, b = orbit(A), orbit(B)
    c = C or ((a.pos[0] + b.pos[0]) / 2, (a.pos[1] + b.pos[1]) / 2, max(a.pos[2], b.pos[2]) + 0.4 * hypot(b.pos[0] - a.pos[0], b.pos[1] - a.pos[1]))
    return fly(a, b, c, f0, f1)


def object_follow(path, az, el, f0, f1, size=0.12):
    """a thrown / falling thing on path(f): the lens takes 4 frames to catch up and eases out over the last 11"""
    def s(f):
        e = f1 - 11; m = min(f, f1)
        tc = f - 3 * (1 - glide((f - f0) / 4)) if f < f0 + 4 else f if f <= e else e + (m - e) * (1 - 0.25 * ((m - e) / 11))
        return orbit({**frame_on(Subj(path(tc), 0.6), az, el, size), "sx": -0.1})
    return s


def ride_beside(path, side, r=3.5, z=0.4):
    """ride beside a projectile / vehicle on path(f), r m to its side, a little behind, looking at it"""
    def s(f):
        a, b, p = path(f - 2), path(f + 2), path(f); ux, uy, _ = _unit(b[0] - a[0], b[1] - a[1])
        return Shot((p[0] - side * uy * r - ux * 1.2, p[1] + side * ux * r - uy * 1.2, p[2] + z), tuple(p), BAND["fov"], 0.0)
    return s


def pan(pos, look0, look1, g0, g1, fov=BAND["fov"]):
    def s(f):
        k = exp(-BAND["creep"] * max(0, f - g1)); L = L3(look0, look1, ez((f - g0) / max(1, g1 - g0)))
        return Shot(tuple(L[i] + (pos[i] - L[i]) * k for i in range(3)), L, fov, 0.0)
    return s


def zoom(o, fov1, g0, g1): return lambda f: orbit(o)._replace(fov=o["fov"] + (fov1 - o["fov"]) * ez((f - g0) / max(1, g1 - g0)))
def bank(m, deg0, deg1, g0, g1): return lambda f: m(f)._replace(roll=radians(deg0 + (deg1 - deg0) * ez((f - g0) / max(1, g1 - g0))))
def calm(o, f0): return creep(o, f0, 0.001)


def mechanism_follow(path, az, el, g0, g1, h=0.6, size0=0.5, size1=0.9):
    """the look slides along an object's path(u), u 0..1 (a pipe from the dome down to the wheel), the object growing"""
    def s(f):
        u = ez((f - g0) / max(1, g1 - g0)); k = _k(size0) + (_k(size1) - _k(size0)) * u
        return orbit(dict(P=path(u), az=az, el=el, fov=BAND["fov"], sy=0, r=(h / (2 * k * _tanh(BAND["fov"]))) * exp(-BAND["creep"] * max(0, f - g1))))
    return s


def pass_by(path, at_f, side, off=3, look_up=1.2):
    """a fixed lens 0.3 m up beside the path: the subject comes at it and rushes past out of frame"""
    a, b, p = path(at_f - 2), path(at_f + 2), path(at_f); ux, uy, d = _unit(b[0] - a[0], b[1] - a[1])
    pos = (p[0] - side * uy * off, p[1] + side * ux * off, p[2] + 0.3)
    v = d / 4; x = sqrt(max(0, (v * off) / radians(0.8) - off * off)); n = ceil(x / max(1e-6, v))
    def s(f): q = path(min(f, at_f - n)); return Shot(pos, (q[0], q[1], q[2] + look_up), BAND["fov"], 0.0)
    return s


def top_down(s, az, f0, size="wide", rate=0.001):
    o = frame_on(s, az, 84, size)
    return lambda f: orbit({**o, "sy": 0, "r": o["r"] * exp(rate * max(0, f - f0))})


def tool_pov(eye, target, g0, g1, fov0=BAND["fov"], fov1=40):
    return lambda f: Shot(tuple(eye), tuple(target), fov0 + (fov1 - fov0) * ez((f - g0) / max(1, g1 - g0)), 0.0)


def macro(obj, az, el, f0, h=0.3, k=0.6, rate=BAND["creep"]):
    return creep(dict(P=obj, az=az, el=el, fov=BAND["fov"], r=h / (2 * k * _tanh(BAND["fov"])), sy=0), f0, rate)


def fact_prop(prop, s, side, f0, near=1.3):
    """a fact prop (thermometer, map) near the lens and off-centre, the subject behind it; pair with rack_focus"""
    hd = head(s); ux, uy, _ = _unit(prop[0] - hd[0], prop[1] - hd[1])
    pos = (prop[0] + ux * near - side * uy * 0.45, prop[1] + uy * near + side * ux * 0.45, prop[2] + 0.1)
    def m(f):
        k = exp(-BAND["creep"] * max(0, f - f0))
        return Shot((hd[0] + (pos[0] - hd[0]) * k, hd[1] + (pos[1] - hd[1]) * k, pos[2]), hd, BAND["fov"], 0.0)
    return m


def rack_focus(f0, f1, a, b):
    """the focus point pulled from a (the prop) to b (the subject) over [f0, f1]: give it to camera.take(focus=...)"""
    return lambda f: L3(a, b, ez((f - f0) / max(1, f1 - f0)))


def time_drift(a, b, g0, g1, side=1, off=3, z=1.4, lead_by=0.25):
    """drift along a line of things a -> b, off m to its side, looking a little ahead"""
    def s(f):
        u = ez((f - g0) / max(1, g1 - g0)); ux, uy, _ = _unit(b[0] - a[0], b[1] - a[1])
        p, q = L3(a, b, u), L3(a, b, min(1, u + lead_by))
        return Shot((p[0] - uy * side * off, p[1] + ux * side * off, a[2] + z), (q[0], q[1], q[2] + 0.5), BAND["fov"], 0.0)
    return s


# ---------------- a move as an animator sets one: a few places, one line, one speed (2026-11-22) ----------------
# Why: a move pinned to many frames lurches at every pin (the rejected Cart test: 16 pins read off stills). A reference
# move is ONE smooth line ridden at ONE smooth speed. So: name a FEW places and the frame the lens reaches each.
def _pchip(X, Y, rest=True):
    """a smooth curve through (X, Y) that never swings past a point (so a speed never reverses and a turn never wobbles)"""
    n = len(X); h = [X[i + 1] - X[i] for i in range(n - 1)]; d = [(Y[i + 1] - Y[i]) / h[i] for i in range(n - 1)]; m = [0.0] * n
    if n == 2: m = [d[0], d[0]]
    else:
        for i in range(1, n - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        for e, a, b2, hh0, hh1 in ((0, d[0], d[1], h[0], h[1]), (n - 1, d[-1], d[-2], h[-1], h[-2])):
            v = ((2 * hh0 + hh1) * a - hh0 * b2) / (hh0 + hh1)
            m[e] = 0.0 if v * a <= 0 else (3 * a if a * b2 <= 0 and abs(v) > 3 * abs(a) else v)
    if rest: m[0] = m[-1] = 0.0                              # it starts from rest and settles: no bump, no dead stop mid-turn
    def f(x):
        x = max(X[0], min(X[-1], x)); i = 0
        while i < n - 2 and x > X[i + 1]: i += 1
        t = (x - X[i]) / h[i]; t2, t3 = t * t, t * t * t
        return (2 * t3 - 3 * t2 + 1) * Y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * Y[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f


def _line_through(P, per=120):
    """one smooth line through the places P (it passes through each): points along it and the distance run at each"""
    Q = [tuple(2 * P[0][i] - P[1][i] for i in range(3))] + list(P) + [tuple(2 * P[-1][i] - P[-2][i] for i in range(3))]; pts = []
    for k in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[k - 1], Q[k], Q[k + 1], Q[k + 2]
        t0 = 0.0; t1 = t0 + math.dist(p0, p1) ** 0.5; t2 = t1 + math.dist(p1, p2) ** 0.5; t3 = t2 + math.dist(p2, p3) ** 0.5     # centripetal: no loops, no overshoot at a tight corner
        for j in range(per + (1 if k == len(Q) - 3 else 0)):
            t = t1 + (t2 - t1) * j / per
            L = lambda a, b, ta, tb: tuple(a[i] + (b[i] - a[i]) * ((t - ta) / (tb - ta) if tb > ta else 0.0) for i in range(3))
            A1, A2, A3 = L(p0, p1, t0, t1), L(p1, p2, t1, t2), L(p2, p3, t2, t3); B1, B2 = L(A1, A2, t0, t2), L(A2, A3, t1, t3); pts.append(L(B1, B2, t1, t2))
    run = [0.0]
    for i in range(1, len(pts)): run.append(run[-1] + math.dist(pts[i - 1], pts[i]))
    return pts, run, [run[min(len(run) - 1, k * per)] for k in range(len(P))]


def route(way, rest=(True, True)):
    """a move through a FEW places: way = [(frame or None, where the lens is, the point it faces[, lens angle]), ...].

    The lens rides one smooth line through the places. Only places that carry a FRAME are timed (the first and the last
    must be); a place with None only shapes the line. So the speed is ONE curve between the few timed places, not a
    stair with a step at every place. The point it faces may be None too (first and last must have one): name the
    FEW real things the move looks at (the board, the gate, the man), not a point per place read off a still. The point it faces and the lens angle ride the SAME line: they depend on how far
    along the lens is, not on the clock, so the aim turns while the lens travels and is home when the lens is home.
    rest = (starts from rest, ends at rest); False on a side lets the shot begin or end at speed (most reference shots do).

    MEASURED 2026-11-22 on the rejected Cart move (route_check.py), which timed all 11 places and keyed the aim as
    angles per place on the clock: the speed was a stair (0.06, 0.8, 1.3, 4.5, 1.5 m a frame, a step at each place)
    and the turn rate had five humps (2.4, 3.4, 10.4 deg a frame, then 0.1 and up to 1.0 again while landing: the aim
    re-turned after the lens had nearly stopped, which reads as overshoot). Check every move with route_check.check()."""
    assert way[0][0] is not None and way[-1][0] is not None, "the first and the last place need a frame"
    pts, run, at = _line_through([w[1] for w in way])
    timed = [(w[0], at[i]) for i, w in enumerate(way) if w[0] is not None]
    dist_at = _pchip([t for t, _ in timed], [d for _, d in timed], rest=False)
    if rest[0] or rest[1]:                                   # rest at an end = no speed there (the curve in between stays one hill)
        F, D = [t for t, _ in timed], [d for _, d in timed]; free = _pchip(F, D, rest=False); both = _pchip(F, D, rest=True)
        if rest[0] and rest[1]: dist_at = both
        else:                                                # one end at rest, the other at speed: blend the two curves across the move
            dist_at = (lambda f: (lambda u: both(f) * (1 - u) + free(f) * u)(smooth((f - F[0]) / (F[-1] - F[0])))) if rest[0] else \
                      (lambda f: (lambda u: free(f) * (1 - u) + both(f) * u)(smooth((f - F[0]) / (F[-1] - F[0]))))
    S = list(at)
    for i in range(1, len(S)): S[i] = max(S[i], S[i - 1] + 1e-6)
    assert way[0][2] is not None and way[-1][2] is not None, "the first and the last place need a point to face"
    aimed = [i for i, w in enumerate(way) if w[2] is not None]
    look = [_pchip([S[i] for i in aimed], [way[i][2][j] for i in aimed], rest=False) for j in range(3)]
    fov_at = _pchip(S, [w[3] if len(w) > 3 else BAND["fov"] for w in way], rest=False)
    def s(f):
        r = max(0.0, min(run[-1], dist_at(f))); lo, hi = 0, len(run) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if run[mid] <= r: lo = mid
            else: hi = mid
        k = (r - run[lo]) / (run[hi] - run[lo]) if run[hi] > run[lo] else 0.0
        p = tuple(pts[lo][i] + (pts[hi][i] - pts[lo][i]) * k for i in range(3))
        return Shot(p, (look[0](r), look[1](r), look[2](r)), fov_at(r), 0.0)
    return s


def match_cut(A, PA, PB):
    """THE OBJECT TRANSITION (user 2026-11-30, Rick's clips: a tyre spinning in the middle of the screen becomes a spinning
    roulette wheel). The take after the cut is take A's framing moved by the offset from object A (its point PA) to
    object B (PB): B lands on the same screen spot at the same size on the cut frame. Give B the same motion (turn speed,
    direction) on the cut. Test: films/_iktest/camera/cam_matrix.py C3 (pilot's spin -> a finned pole: 4.7 px, 0.97 x).
        take(96, 150, a); take(150, 178, match_cut(a, pilot_point, prop_point))"""
    d = tuple(PB[i] - PA[i] for i in range(3))
    return lambda f: (lambda s: Shot(tuple(s.pos[i] + d[i] for i in range(3)), tuple(s.look[i] + d[i] for i in range(3)), s.fov, s.roll))(A(f))
