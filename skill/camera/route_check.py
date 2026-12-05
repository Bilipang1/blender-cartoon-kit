"""MEASURE A CAMERA MOVE BEFORE ANYONE SEES IT (user 2026-11-22 on the route-based Cart move: "not smooth, overshooting").
No Blender, no render: it walks a move frame by frame and FAILS it when

  1. SPEED: the lens speeds up and slows more often than the move has timed legs (a stair: a step at every place).
     Counted on the change of speed from frame to frame: a smooth leg has ONE push and ONE brake,
  2. PATH: on the way to a place the lens gets further from it again (it went past and came back), or the line swings
     wide of the straight way between two places by more than a quarter of that way,
  3. TURN: the turn rate has more than one hump inside one turn (the aim hunts), or the aim reverses,
  4. SETTLE: in the last leg the thing the move ends on slides one way in the picture and then back (the aim leads or
     lags the path), or the lens is still moving at more than 1/20 of its top speed on the last frame... unless hot=True.

    python route_check.py                 checks the Cart move's places (the rejected one) with route()
    from route_check import check; check(move, f0, f1, places=[...], end_on=(x, y, z))      in a shot script, before preview()

`move` is any frame -> Shot function of cam_moves. Returns True when it passes; prints the numbers either way.
"""
import math, sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import cam_moves as C


def _humps(v, floor):
    """how many separate hills a curve has (a dip must go under 80 % of the lower hill beside it to count)"""
    tops = [i for i in range(1, len(v) - 1) if v[i] > floor and v[i] >= v[i - 1] and v[i] > v[i + 1]]
    keep = []
    for i in tops:
        if keep and min(v[keep[-1]:i + 1]) > 0.8 * min(v[keep[-1]], v[i]):
            if v[i] > v[keep[-1]]: keep[-1] = i
        else: keep.append(i)
    return keep


def check(move, f0, f1, places=None, end_on=None, hot=False, quiet=False, phases=1):
    """places = the way given to route() (frames may be None); end_on = the thing the move ends on; hot = it may end at
    speed; phases = how many moves this really is (a slow push and THEN a flight = 2): each phase may push once, brake
    once and turn once. Timing more places does not buy more."""
    S = [move(f) for f in range(f0, f1 + 1)]; P = [s.pos for s in S]; n = len(S); bad = []
    aim = []
    for s in S:
        d = [s.look[i] - s.pos[i] for i in range(3)]; L = math.hypot(*d); aim.append([x / L for x in d])
    spd = [math.dist(P[i], P[i + 1]) for i in range(n - 1)]
    trn = [math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(aim[i], aim[i + 1])))))) for i in range(n - 1)]
    top = max(spd) or 1e-9; legs = phases
    acc = [abs(spd[i + 1] - spd[i]) for i in range(n - 2)]; ha = _humps([0.0] + acc + [0.0], max(0.15 * (max(acc) or 1e-9), 0.01 * top))      # a change under 1 % of the top speed a frame is rounding, not a step (an even push has no other)
    if len(ha) > 2 * legs: bad.append(f"SPEED: {len(ha)} pushes and brakes in {legs} phase(s) (frames {[f0 + i for i in ha]}): the speed is a stair, not one curve")
    if not hot and spd[-1] > 0.05 * top and top > 1e-6: bad.append(f"SETTLE: still at {100 * spd[-1] / top:.0f} % of top speed on the last frame")
    ht = _humps([0.0] + trn + [0.0], max(0.02, min(0.4, 0.15 * max(trn))))      # 2026-11-23: never under 0.02 deg a frame (1 pixel at full size). A straight back-off on a slanted line turns by rounding only (1e-6 deg), and those were counted as 8 humps
    if places:                                              # one turn per timed leg is allowed; more = the aim hunts
        if len(ht) > legs: bad.append(f"TURN: the turn rate has {len(ht)} humps in {legs} phase(s) (frames {[f0 + i for i in ht]}, {[round(trn[max(0, i - 1)], 1) for i in ht]} deg a frame): the aim hunts")
        for k in range(len(places) - 1):
            pa, pb = places[k][1], places[k + 1][1]; ch = math.dist(pa, pb)
            a = min(range(n), key=lambda i: math.dist(P[i], pa)); b = min(range(n), key=lambda i: math.dist(P[i], pb))      # the frames nearest each place (a place may carry no frame)
            if ch < 1e-6 or b <= a: continue
            d = [math.dist(P[i], pb) for i in range(a, b + 1)]
            back = max((d[i + 1] - d[i] for i in range(len(d) - 1)), default=0.0)
            if back > 0.02 * ch: bad.append(f"PATH: on the way to place {k + 1} the lens backs away from it by {back:.2f} m in one frame")
            u = [(pb[i] - pa[i]) / ch for i in range(3)]; wide = 0.0
            for i in range(a, b + 1):
                w = [P[i][j] - pa[j] for j in range(3)]; t = sum(x * y for x, y in zip(w, u)); wide = max(wide, math.dist(w, [t * x for x in u]))
            if wide > 0.25 * ch: bad.append(f"PATH: between places {k} and {k + 1} the line swings {wide:.1f} m wide of a {ch:.1f} m way")
    else:
        if len(ht) > 2: bad.append(f"TURN has {len(ht)} humps")
    if end_on:                                              # where the thing the move ends on sits, left-right and up-down of the aim, over the last third
        off = []
        for i in range(2 * n // 3, n):
            d = [end_on[j] - P[i][j] for j in range(3)]
            off.append(((math.degrees(math.atan2(d[0], d[1]) - math.atan2(aim[i][0], aim[i][1])) + 180) % 360 - 180, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])) - math.asin(aim[i][2]))))
        for ax, nm in ((0, "sideways"), (1, "up-down")):
            v = [o[ax] for o in off]; dv = [v[i + 1] - v[i] for i in range(len(v) - 1)]
            swing = max(v) - min(v); turnbacks = sum(1 for i in range(len(dv) - 1) if dv[i] * dv[i + 1] < 0 and abs(dv[i]) > 0.05 and abs(dv[i + 1]) > 0.05)
            if turnbacks and swing > 1.0: bad.append(f"SETTLE: the end subject slides {nm} {swing:.1f} deg and comes back ({turnbacks} reversal): the aim does not follow the path")
    if not quiet:
        print("frame  speed m/f  turn deg/f")
        for i in range(n - 1): print(f"{f0 + i:5d}  {spd[i]:8.3f}  {trn[i]:8.2f}  " + "#" * int(40 * spd[i] / top))
    print("ROUTE_OK" if not bad else "ROUTE_FAIL\n  " + "\n  ".join(bad))
    return not bad


def cart_places():
    """the rejected Cart move's places (ref_cart.py), rebuilt here without Blender"""
    TAN = math.tan(math.radians(12)); GATE, U = (4.25, 12.0), (-0.269, 0.963); AC = (U[1], -U[0])
    H = lambda x, y: 0.0 if y <= 12 else -TAN * (min(y, 260.0) - 12)
    def road(s, off=0.0, h=0.0):
        x, y = GATE[0] + U[0] * s + AC[0] * off, GATE[1] + U[1] * s + AC[1] * off; return (x, y, H(x, y) + h)
    A, G = road(100), road(100, h=2.35)
    def toward(pos, right, pitch):
        dx, dy = A[0] + right - pos[0], A[1] - pos[1]; d = math.hypot(dx, dy)
        return (pos[0] + dx / d * 20, pos[1] + dy / d * 20, pos[2] + 20 * math.tan(math.radians(pitch)))
    P5, P6, P7, P8 = (-1.2, 12.0, 13.8), (-2.5, 24.0, 12.0), road(36, 3.0, 5.0), road(82, 1.5, 2.8)
    return [(0, (-2.95, 7.25, 0.78), (-2.0, 8.9, 0.9), 62), (6, (-2.85, 7.40, 0.80), (-2.0, 8.9, 0.9), 62), (10, (-2.6, 5.6, 2.6), (0.4, 10, 2.4), 66),
            (14, (-2.0, 3.2, 6.0), (4.0, 10, 5.0), 70), (17, (-1.6, 3.6, 9.8), (6.1, 11.6, 8.5), 73), (20, (-1.3, 6.5, 12.8), (4.25, 11.6, 11.0), 74),
            (23, P5, toward(P5, 60, -14), 73), (26, P6, toward(P6, 24, -14), 72), (32, P7, toward(P7, 12, -11), 68), (46, P8, toward(P8, 0, -8), 62),
            (56, road(92, 0.0, 2.5), G, 60)], G


if __name__ == "__main__":
    way, G = cart_places(); q = "-q" in sys.argv
    print("1. THE REJECTED MOVE'S TIMING: all 11 places timed")
    check(C.route(way), 0, 56, places=way, end_on=G, quiet=True, phases=2)
    few = [(w[0] if i in (0, 1, len(way) - 1) else None,) + tuple(w[1:]) for i, w in enumerate(way)]
    print("2. THREE PLACES TIMED (start, end of the slow push, landing), still a point to face at every place")
    check(C.route(few), 0, 56, places=few, end_on=G, quiet=True, phases=2)
    board, hill = way[0][2], (-3.8, 40.9, -3.1)      # the hill = a point on the road 30 m out, 3 m up
    real = [(w[0], w[1], board if i < 2 else hill if i == 5 else G if i >= 8 and i in (8, len(few) - 1) else None, w[3]) for i, w in enumerate(few)]
    print("3. THREE PLACES TIMED, facing three real things (the board, the hillside, the general from two places out)")
    check(C.route(real), 0, 56, places=real, end_on=G, quiet=q, phases=2)
    print("   What is left in case 3 is in the PLACES, not in route(): the last two places step 1.5 m sideways within 18 m of the")
    print("   general, so his bearing swings 0.8 deg a frame while the lens lands. A landing runs straight at its subject.")
