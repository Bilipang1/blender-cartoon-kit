# Colour lint (blender-cartoon-look §2a): every colour in a Blender script is written as hx("#rrggbb") / hx4(...) from
# cl_lib, never a raw number tuple (Blender reads those as LINEAR: sniper r7's brass (1.0, 0.66, 0.2) rendered as pale
# butter #ffd47c). Run before every render:  python color_lint.py <script.py> [...]   -> exit 1 on any finding.
# Flags a literal tuple of 3-4 numbers in 0..1 (not all 0 / all 1) that is
#   - assigned to a socket whose name contains "Color" (.inputs["Base Color"].default_value = (...)) or to a .color, or
#   - passed to a function whose name contains mat / metal / plain / paint / col / emit / light / tint.
# A deliberate linear value (a multiply factor): end the line with  # linear .  A tuple on that line that is no colour
# (a texture span / size passed to a material helper): end the line with  # lint:ok
import ast, sys

CALL_HINTS = ("mat", "metal", "plain", "paint", "col", "emit", "light", "tint")

def colour_tuple(n):
    if isinstance(n, ast.Starred): n = n.value
    if not isinstance(n, ast.Tuple) or len(n.elts) not in (3, 4): return False
    v = []
    for e in n.elts:
        if isinstance(e, ast.Starred):  # (*lin(...), 1) / (*col, 1): not a literal
            return False
        if not (isinstance(e, ast.Constant) and isinstance(e.value, (int, float))): return False
        v.append(float(e.value))
    rgb = v[:3]
    return all(0 <= x <= 1 for x in rgb) and not (all(x == 0 for x in rgb) or all(x == 1 for x in rgb))

def target_is_colour(t):
    if isinstance(t, ast.Attribute) and t.attr == "color": return True
    if isinstance(t, ast.Attribute) and t.attr == "default_value":
        s = t.value
        if isinstance(s, ast.Subscript) and isinstance(s.slice, ast.Constant) and isinstance(s.slice.value, str):
            return "color" in s.slice.value.lower()
    return False

def lint(path):
    src = open(path, encoding="utf-8").read(); lines = src.splitlines(); out = []
    def hit(node, why):
        ln = lines[node.lineno - 1]
        if ln.rstrip().endswith(("# linear", "# lint:ok")): return
        out.append("%s:%d: %s  ->  %s" % (path, node.lineno, why, ln.strip()[:110]))
    for node in ast.walk(ast.parse(src, path)):
        if isinstance(node, ast.Assign) and colour_tuple(node.value) and any(target_is_colour(t) for t in node.targets):
            hit(node, "raw colour tuple on a colour socket: write hx4(\"#rrggbb\")")
        if isinstance(node, ast.Call):
            f = node.func; name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            if any(h in name.lower() for h in CALL_HINTS):
                for a in list(node.args) + [k.value for k in node.keywords]:
                    if colour_tuple(a): hit(node, "raw colour tuple passed to %s(): write hx(\"#rrggbb\")" % name)
    return out

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("usage: python color_lint.py <script.py> [...]")
    found = [f for p in sys.argv[1:] for f in lint(p)]
    print("\n".join(found) if found else "color_lint PASS (%d file%s)" % (len(sys.argv) - 1, "s" * (len(sys.argv) > 2)))
    if found: print("color_lint FAIL: %d raw colour%s" % (len(found), "s" * (len(found) > 1)))
    sys.exit(1 if found else 0)
