"""The Breakwit prison in real 3D (Blender's Cycles through the bpy package).
   python world3d.py banner|logo OUT.png [scale] [samples] ASSETS_DIR
Sable himself is put in afterwards by brand.py; here he is only an invisible card that throws his shadow."""
import bpy, sys, math, random
from math import pi, sin, cos, radians
from mathutils import Vector, noise as mnoise
kind, OUT, SCALE, SPP, ASSETS = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
random.seed(4); R = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; link = lambda o: (sc.collection.objects.link(o), o)[1]
BANNER = kind == "banner"
RW, RH = (2560, 1440) if BANNER else (1600, 1600)
CAMZ, DIST, Y0 = (2.5, 28.8, -1.2) if BANNER else (0.0, 26.0, -1.2)


def at(px, py, y):
    """World point that lands on banner pixel (px, py) at depth y."""
    k = (y - (Y0 - DIST)) / DIST
    return Vector(((px - RW / 2) / 100 * k, y, CAMZ + ((RH / 2 - py) / 100 - CAMZ) * k))


# ── materials ──
def mat(name, col, rough=.6, metal=0, bump=(), var=0, col2=None, vscale=3, emit=None, strength=0, spread=(.45, .6), wet=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = strength
    g = N.new("ShaderNodeTexCoord") if bump or col2 or wet else None
    if col2:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = vscale; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = .65
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = spread
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*col2, 1)
        L.new(g.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"])
        if metal:                                                    # rust is not metal
            q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value = spread; q.inputs[3].default_value, q.inputs[4].default_value = metal, .1
            L.new(n.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs["Metallic"])
            q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value = spread; q.inputs[3].default_value, q.inputs[4].default_value = rough, .85
            L.new(n.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs["Roughness"])
    if wet:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = wet; n.inputs["Detail"].default_value = 3
        q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .47, .56, rough, .06
        L.new(g.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs["Roughness"])
    last = None
    for s, st, d in bump:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .6
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = st; b.inputs["Distance"].default_value = d
        L.new(g.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], b.inputs["Height"])
        if last: L.new(last.outputs[0], b.inputs["Normal"])
        last = b
    if last: L.new(last.outputs[0], p.inputs["Normal"])
    return m


STONES = [mat(f"stone{i}", c, .82, bump=((1.1, .9, .45), (4, .9, .20), (16, .8, .06), (60, .5, .012)), col2=c2, vscale=2.2, spread=(.40, .62))
          for i, (c, c2) in enumerate((((.20, .215, .245), (.06, .07, .085)), ((.27, .28, .30), (.09, .10, .115)), ((.15, .165, .20), (.05, .06, .075)), ((.23, .23, .24), (.07, .085, .078))))]
MORTAR = mat("mortar", (.045, .047, .055), .95, bump=((9, .6, .05),))
STEEL = mat("steel", (.42, .44, .48), .34, 1, bump=((14, .16, .02),), col2=(.10, .055, .035), vscale=3.2, spread=(.52, .66))
DARK = mat("dark steel", (.16, .17, .20), .42, 1, bump=((10, .2, .02),), col2=(.05, .035, .03), vscale=2.4, spread=(.5, .68))
WIRE = mat("wire", (.62, .65, .70), .28, 1)
CONC = mat("concrete", (.13, .135, .15), .62, bump=((1.1, .35, .12), (9, .35, .03), (40, .25, .008)), col2=(.075, .08, .09), vscale=.9, spread=(.35, .7), wet=.42)
STEP = mat("step", (.15, .155, .17), .75, bump=((3, .4, .06), (24, .35, .012)), col2=(.09, .095, .11), vscale=1.4, spread=(.35, .7))
SKIN = mat("skin", (.24, .33, .24), .55, bump=((7, .7, .06), (30, .5, .015)), col2=(.10, .13, .09), vscale=4, spread=(.42, .68))
RAG = mat("rag", (.05, .06, .065), .95, bump=((6, .8, .08), (50, .4, .01)), col2=(.10, .09, .08), vscale=5)
EYE = mat("eye", (.5, 1, .3), emit=(.55, 1, .22), strength=22)
BRASS = mat("brass", (.55, .38, .13), .33, 1, bump=((18, .25, .015),), col2=(.16, .10, .04), vscale=6, spread=(.5, .72))
BONE = mat("bone letters", (.80, .765, .69), .55, bump=((5, .12, .02), (40, .15, .005)), col2=(.62, .58, .51), vscale=2.2, spread=(.5, .85))
RED = mat("red letters", (.60, .035, .02), .45, bump=((5, .12, .02), (40, .15, .005)), col2=(.44, .02, .012), vscale=2.2, spread=(.5, .85))
CHALKY = mat("tagline", (.62, .70, .82), .8, emit=(.5, .62, .82), strength=.28)


# ── building blocks ──
def box(a, b, m, bevel=.03, wob=0):
    a, b = Vector(a), Vector(b); c, h = (a + b) / 2, (b - a) / 2
    me = bpy.data.meshes.new("box"); v = [(sx * h.x, sy * h.y, sz * h.z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    if wob: v = [tuple(x + R(-wob, wob) for x in q) for q in v]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = link(bpy.data.objects.new("box", me)); o.location = c
    if bevel: d = o.modifiers.new("b", "BEVEL"); d.width = bevel; d.segments = 3
    for p in me.polygons: p.use_smooth = bool(bevel)
    return o


def tube(pts, r, m, closed=False, res=6):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_smooth = True; cu.materials.append(m); return link(bpy.data.objects.new("tube", cu))


def chain(a, b, r, m, sag=0, th=.30):
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / (r * 2.15))); u0 = (b - a).normalized()
    P = [a.lerp(b, i / n) + Vector((0, 0, -sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for i in range(n):
        c = (P[i] + P[i + 1]) / 2; u = (P[i + 1] - P[i]).normalized(); s = u.cross(Vector((0, 1, 0))).normalized(); w = u.cross(s)
        v = (s if i % 2 else w) * .92 + (w if i % 2 else s) * .38; v.normalize()
        L, q = r * 1.42, r * .78
        tube([c + u * (max(-1, min(1, 1.5 * cos(t))) * (L - q) + cos(t) * q) + v * sin(t) * q for t in [k * 2 * pi / 28 for k in range(28)]], r * th, m, True, 4)


def wall(x0, x1, z0, z1, y, holes, bh=.98, bw=(1.5, 2.6), depth=.9, lintel=True):
    """Laid stone blocks, cut around the openings."""
    box((x0, y + .12, z0), (x1, y + .13, z1), MORTAR, 0) if not holes else None
    z, row = z0, 0
    while z < z1:
        spans = [(x0, x1)]
        for hx0, hz0, hx1, hz1 in holes:
            if z + bh > hz0 + .02 and z < hz1 - .02: spans = [q for s in spans for q in ((s[0], min(s[1], hx0)), (max(s[0], hx1), s[1])) if q[1] - q[0] > .05]
        for a, b in spans:
            x = a
            while x < b - .01:
                w = R(*bw) * (.55 if x == a and row % 2 else 1); e = b if b - x - w < .7 else x + w
                box((x + .035, y + R(-.07, .06), z + .035), (e - .035, y + depth, z + bh - .035), random.choice(STONES), .09, .035)
                box((x, y + .14, z), (e, y + depth - .02, z + bh), MORTAR, 0); x = e
        for hx0, hz0, hx1, hz1 in holes if lintel else ():
            for lo, hi in ((max(z, hz1 + .06), z + bh), (z, min(z + bh, hz0 - .06))):
                if z + bh > hz0 + .02 and z < hz1 - .02 and hi - lo > .06: box((hx0 - .02, y - .02, lo), (hx1 + .02, y + depth, hi), random.choice(STONES), .05, .02)
        z += bh; row += 1


def zombie(name, head, s, shoulders, hands, tilt=0, look=(0, 0)):
    """A dead man out of flesh-like metaballs: long skull, open jaw, sunken eyes, hunched back, arms to the bars."""
    H = Vector(head)
    def blob(nm, parts, m, thr=.35, res=.055):
        mb = bpy.data.metaballs.new(nm); mb.resolution = mb.render_resolution = res * s; mb.threshold = thr; o = link(bpy.data.objects.new(nm, mb))
        for p, r, neg in parts:
            e = mb.elements.new(); e.co = p; e.radius = r * 1.52; e.use_negative = neg
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m)
        for p in me.polygons: p.use_smooth = True
        for v in me.vertices: v.co += v.normal * mnoise.noise(v.co * 4.2 / s) * .045 * s
        return link(bpy.data.objects.new(nm, me))
    def run(a, b, r0, r1, n=9): a, b = Vector(a), Vector(b); return [(a.lerp(b, i / n), r0 + (r1 - r0) * i / n, False) for i in range(n + 1)]
    ct, st = cos(tilt), sin(tilt)
    rel = lambda x, y, z: H + Vector((x * ct - z * st, y, x * st + z * ct)) * s
    lx, lz = look
    sk = [(rel(0, .05, .12), .36, 0), (rel(0, .12, .20), .34, 0), (rel(0, -.02, -.02), .30, 0), (rel(-.13, -.06, -.10), .15, 0), (rel(.13, -.06, -.10), .15, 0),
          (rel(0, -.08, -.40), .15, 0), (rel(-.09, -.02, -.33), .13, 0), (rel(.09, -.02, -.33), .13, 0), (rel(0, -.27, -.05), .075, 0), (rel(0, -.20, .12), .15, 0),
          (rel(-.35, .08, 0), .07, 0), (rel(.35, .08, 0), .07, 0)]
    sk += [(rel(-.14, -.33, .03), .115, 1), (rel(.14, -.33, .03), .115, 1), (rel(0, -.36, -.24), .12, 1), (rel(-.06, -.34, -.23), .08, 1), (rel(.06, -.34, -.23), .08, 1)]
    blob(name + "skull", sk, SKIN, res=.034)
    for x in (-.135, .135):
        me = bpy.data.meshes.new("eye"); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.043 * s); bm.to_mesh(me); me.materials.append(EYE)
        link(bpy.data.objects.new("eye", me)).location = rel(x + lx, -.245, .035 + lz)
    n0, base = rel(0, .06, -.35), H + Vector((0, .30, -.72)) * s; a, b = (Vector(q) for q in shoulders)
    blob(name + "neck", run(n0, base, .13, .17), SKIN, res=.05)
    body = run(a, b, .22, .22) + run(base, base + Vector((0, .15, -2.2)) * s, .40, .33, 12) + run(a, a.lerp(b, .5) + Vector((0, .1, -1.6)) * s, .24, .28) + run(b, a.lerp(b, .5) + Vector((0, .1, -1.6)) * s, .24, .28)
    blob(name + "coat", [(p, r * (1.0 + .0), n) for p, r, n in body], RAG, res=.075)
    for sh, (el, wr) in zip((a, b), hands):
        if el is None: continue
        el, wr = Vector(el), Vector(wr)
        blob(name + "sleeve", run(sh, sh.lerp(el, .85), .19, .15), RAG, res=.06); blob(name + "arm", run(sh.lerp(el, .7), el, .11, .10, 5) + run(el, wr, .10, .065), SKIN, res=.04)


def grip(bar_x, bar_y, z, s=1, side=1, r=.13):
    """A hand closed round an upright bar."""
    for k in range(4):
        zz = z - k * .115 * s; rr = r + .035
        pts = [(bar_x + cos(t) * rr * side, bar_y - sin(t) * rr, zz + sin(t * 2) * .012 - .02 * k * 0) for t in [radians(q) for q in range(-35, 200, 14)]]
        tube(pts, .052 * s * (1 - .06 * abs(k - 1)), SKIN, res=5)
    tube([(bar_x + rr * side * 1.1, bar_y + .14, z + .05), (bar_x + rr * side * 1.25, bar_y + .06, z - .2), (bar_x + rr * side * 1.1, bar_y + .16, z - .42)], .10 * s, SKIN)


def rock(p, r, m=None):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    sd = Vector((R(0, 99), R(0, 99), R(0, 99)))
    for v in bm.verts: n = v.co.normalized(); v.co *= 1 + .55 * mnoise.noise(n * 1.3 + sd) + .2 * mnoise.noise(n * 3 + sd); v.co.z *= .62
    me = bpy.data.meshes.new("rock"); bm.to_mesh(me); me.materials.append(m or random.choice(STONES)); o = link(bpy.data.objects.new("rock", me)); o.location = p; o.rotation_euler = (R(-.3, .3), R(-.3, .3), R(0, 6))


def area(p, to, size, watts, c, spread=180, sy=None):
    d = bpy.data.lights.new("a", "AREA"); d.energy = watts; d.color = c; d.size = size; d.spread = radians(spread)
    if sy: d.shape = "RECTANGLE"; d.size_y = sy
    o = link(bpy.data.objects.new("a", d)); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o


def spot(p, to, watts, c, angle, soft=.3, blend=.5):
    d = bpy.data.lights.new("s", "SPOT"); d.energy = watts; d.color = c; d.spot_size = radians(angle); d.spot_blend = blend; d.shadow_soft_size = soft
    o = link(bpy.data.objects.new("s", d)); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); return o


def card(img, a, b, c, d, emit=0, camera=True, shadow=True, rough=.9, tint=1.0):
    """A picture on a plane: corners top left, top right, bottom right, bottom left."""
    me = bpy.data.meshes.new("card"); me.from_pydata([a, b, c, d], [], [(0, 3, 2, 1)]); uv = me.uv_layers.new()
    for l, q in zip(uv.data, ((0, 1), (0, 0), (1, 0), (1, 1))): l.uv = q
    m = bpy.data.materials.new("card"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); t.extension = "CLIP"
    L.new(t.outputs[1], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = rough
    if emit: L.new(t.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit; p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Specular IOR Level"].default_value = 0
    else: L.new(t.outputs[0], p.inputs["Base Color"])
    me.materials.append(m); o = link(bpy.data.objects.new("card", me)); o.visible_camera = camera; o.visible_shadow = shadow; return o


def text(s, m, height, loc, depth=.4, bevel=.02, xs=1.0, space=1.0):
    f = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"); cu = bpy.data.curves.new("t", "FONT"); cu.font = f; cu.body = s; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.space_character = space
    o = link(bpy.data.objects.new("t", cu)); bpy.context.view_layer.update(); k = height / o.dimensions.y; cu.size *= k; cu.extrude = depth / 2; cu.materials.append(m)
    bpy.context.view_layer.update(); lo = min(v[1] for v in o.bound_box); o.rotation_euler = (pi / 2, 0, 0); o.scale = (xs, 1, 1); o.location = (loc[0], loc[1] + depth / 2, loc[2] - lo); bpy.context.view_layer.update(); return o


def bars(x0, x1, z0, z1, y, xs, r, m=None, cross=()):
    for x in xs: tube([(x, y, z0 - .1), (x, y, z1 + .1)], r, m or STEEL)
    for z in cross: box((x0, y - .06, z - .11), (x1, y + .06, z + .11), m or STEEL, .02)


def frame(x0, z0, x1, z1, y, w=.16, d=.5, m=None):
    m = m or DARK
    for a, b in (((x0 - w, y - .12, z0 - w), (x0, y + d, z1 + w)), ((x1, y - .12, z0 - w), (x1 + w, y + d, z1 + w)), ((x0 - w, y - .12, z1), (x1 + w, y + d, z1 + w)), ((x0 - w, y - .12, z0 - w), (x1 + w, y + d, z0))): box(a, b, m, .025)
    n = 5
    for i in range(n):
        for z in (z0 - w / 2, z1 + w / 2):
            import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.045); me = bpy.data.meshes.new("rivet"); bm.to_mesh(me); me.materials.append(STEEL)
            link(bpy.data.objects.new("rivet", me)).location = (x0 + (x1 - x0) * (i + .5) / n, y - .12, z)


def bent(x, bend, z0, z1, y, r, m=None):
    P = []
    for i in range(61): t = i / 60; P.append((x + bend * sin(pi * max(0, min(1, (t - .08) / .84))) ** 2, y - .10 * abs(bend) * sin(pi * t), z0 - .1 + t * (z1 - z0 + .2)))
    tube(P, r, m or STEEL)


def coil(x0, x1, y, z, r, turns_per=1.05):
    n = int((x1 - x0) * 46); P = []
    for i in range(n + 1): t = i / n; a = t * (x1 - x0) * turns_per * 2 * pi; P.append(Vector((x0 + t * (x1 - x0) + .1 * sin(a * .37), y + sin(a) * r * .8, z + cos(a) * r + .06 * sin(a * .21))))
    tube(P, .022, WIRE, res=2)
    for i in range(8, n, 15):
        u = (P[i + 1] - P[i - 1]).normalized(); s = u.cross(Vector((.3, 1, .2))).normalized(); q = u.cross(s)
        for k in (s, q): tube([P[i] - k * .10, P[i] + k * .10], .014, WIRE, res=1)
        tube([P[i] - u * .05, P[i] + u * .05], .036, WIRE, res=2)


def padlock(x, y, z, s=1):
    box((x - .30 * s, y - .13 * s, z - .52 * s), (x + .30 * s, y + .13 * s, z), BRASS, .06 * s)
    tube([(x + cos(t) * .19 * s, y, z + (.18 + max(0, sin(t)) * .19) * s if 0 <= t <= pi else z) for t in [pi * k / 16 for k in range(17)]], .055 * s, STEEL)
    for q in (-1, 1): tube([(x + q * .19 * s, y, z - .05), (x + q * .19 * s, y, z + .19 * s)], .055 * s, STEEL)
    tube([(x, y - .135 * s, z - .22 * s), (x, y - .14 * s, z - .22 * s)], .065 * s, MORTAR); box((x - .025 * s, y - .142 * s, z - .40 * s), (x + .025 * s, y - .12 * s, z - .2 * s), MORTAR, 0)


def tower(p, s):
    x, y, z = p; b = lambda a, c, m=MORTAR: box((x + a[0] * s, y + a[1] * s, z + a[2] * s), (x + c[0] * s, y + c[1] * s, z + c[2] * s), m, 0)
    b((-1.3, -1.3, 0), (1.3, 1.3, .15)); b((-1.0, -1.0, .15), (1.0, 1.0, .75)); b((-1.45, -1.45, 1.65), (1.45, 1.45, 1.78)); b((-.95, -.95, 1.78), (.95, .95, 2.05)); b((-.5, -.5, 2.05), (.5, .5, 2.3))
    for i in (-1, 1):
        for j in (-1, 1): b((i * .95 - .06, j * .95 - .06, .7), (i * .95 + .06, j * .95 + .06, 1.7)); tube([(x + i * 1.0 * s, y + j * 1.0 * s, z), (x + i * 1.5 * s, y + j * 1.2 * s, z - 9 * s)], .09 * s, MORTAR)
    for k in range(4):
        for i in (-1, 1): tube([(x + i * (1.05 + k * .12) * s, y - 1.1 * s, z - k * 2 * s), (x - i * (1.15 + k * .12) * s, y - 1.1 * s, z - (k + 1) * 2 * s)], .05 * s, MORTAR)
    b((-.8, -.2, .8), (.8, .2, 1.6), mat("tower glow", (.9, .95, 1), emit=(.85, .93, 1.0), strength=2.2))


# ── the two pictures ──
def build_banner():
    WY = 2.0
    def hole(a, b, c, d): p, q = at(a, d, WY), at(c, b, WY); return (p.x, p.z, q.x, q.z)
    win, gate = hole(520, 516, 846, 838), hole(1716, 520, 2046, 868)
    cl, cr = hole(70, 640, 352, 868), hole(2208, 640, 2490, 868)
    G = at(0, 884, Y0).z                                              # the ground he stands on
    wall(-16.5, 16.5, G - .1, G + 13.5, WY, [win, gate, cl, cr])
    # night outside the window
    card(ASSETS + "/sky.png", at(330, 330, 14), at(1040, 330, 14), at(1040, 1040, 14), at(330, 1040, 14), emit=1.08, shadow=False)
    tower(at(770, 668, 9), .62)
    x0, z0, x1, z1 = win; coil(x0 - .5, x1 + .5, 5, z0 + .55, .34); box((x0 - 2, 5.3, z0 - 3), (x1 + 2, 5.6, z0 + .2), STONES[2], 0)
    frame(x0, z0, x1, z1, WY); mid = (x0 + x1) / 2; w = x1 - x0
    for f, b in ((.07, 0), (.93, 0)): bent(x0 + w * f, 0, z0, z1, WY + .2, .095)
    bent(mid - w * .16, -w * .22, z0, z1, WY + .2, .10); bent(mid + w * .16, w * .22, z0, z1, WY + .2, .10)
    # the dead behind the gate
    x0, z0, x1, z1 = gate; w = x1 - x0; h = z1 - z0; frame(x0, z0, x1, z1, WY); by = WY + .12
    bx = [x0 + w * f for f in (.06, .235, .41, .59, .765, .94)]; bars(x0, x1, z0, z1, by, bx, .085, cross=(z0 + h * .17, z1 - h * .13))
    box((x0 - 1, WY + 5.0, z0 - 1), (x1 + 1, WY + 5.1, z1 + 1), STONES[2], 0); box((x0 - 1, WY + .9, z0 - .3), (x1 + 1, WY + 5, z0 - .05), STONES[2], 0)
    for x in (x0 - .9, x1 + .8): box((x, WY + .9, z0 - 1), (x + .1, WY + 5, z1 + 1), STONES[0], 0)
    X = lambda f: x0 + w * f; Z = lambda f: z0 + h * f
    zombie("za", (X(.325), WY + .80, Z(.60)), .98, ((X(.10), WY + 1.15, Z(.33)), (X(.54), WY + 1.2, Z(.36))), (((X(.02), WY + .75, Z(.16)), (bx[1] - .05, by + .22, Z(.36))), (None, None)), tilt=.16, look=(-.02, 0))
    zombie("zb", (X(.68), WY + .85, Z(.70)), 1.05, ((X(.46), WY + 1.25, Z(.42)), (X(.93), WY + 1.25, Z(.40))), (((X(.40), WY + .8, Z(.26)), (bx[3] - .05, by + .22, Z(.40))), ((X(1.0), WY + .8, Z(.24)), (bx[5] - .05, by + .2, Z(.50)))), tilt=-.12, look=(-.03, 0))
    zombie("zc", (X(.12), WY + 2.6, Z(.80)), .95, ((X(-.10), WY + 2.9, Z(.56)), (X(.34), WY + 2.9, Z(.56))), ((None, None), (None, None)), tilt=-.2)
    zombie("zd", (X(.92), WY + 3.0, Z(.86)), .92, ((X(.70), WY + 3.2, Z(.62)), (X(1.15), WY + 3.2, Z(.62))), ((None, None), (None, None)), tilt=.22)
    zombie("ze", (X(.47), WY + 3.4, Z(.82)), .9, ((X(.25), WY + 3.6, Z(.58)), (X(.68), WY + 3.6, Z(.58))), ((None, None), (None, None)), tilt=.05)
    grip(bx[1], by, Z(.42), 1.05, -1); grip(bx[3], by, Z(.46), 1.1, -1); grip(bx[5], by, Z(.56), 1.0, 1)
    chain((bx[0], by - .16, Z(.22)), (X(.5), by - .22, Z(.13)), .125, STEEL, .10); chain((X(.5), by - .22, Z(.13)), (bx[5], by - .16, Z(.22)), .125, STEEL, .10); padlock(X(.5), by - .32, Z(.12), .72)
    area((X(.5), WY + 4.6, Z(.55)), (X(.5), WY, Z(.5)), 3.4, 300, (.22, 1.0, .52)); spot((X(.35), WY - 7, Z(.75)), (X(.5), WY + 1, Z(.55)), 2300, (.55, .95, .85), 17, .3, .6)
    # cells further along
    for (x0, z0, x1, z1), sg in ((cl, 1), (cr, -1)):
        frame(x0, z0, x1, z1, WY); w = x1 - x0; bars(x0, x1, z0, z1, WY + .12, [x0 + w * (i + .5) / 6 for i in range(6)], .08, cross=(z0 + .5, z1 - .45)); box((x0 - 1, WY + 3, z0 - 1), (x1 + 1, WY + 3.1, z1 + 1), STONES[2], 0)
        xm = x0 + w * (.5 if sg > 0 else .5) + .02; zombie("s" + str(sg), (xm, WY + 1.3, z0 + 1.55), .95, ((xm - .7, WY + 1.6, z0 + .75), (xm + .7, WY + 1.6, z0 + .75)), ((None, None), (None, None)), tilt=.1 * sg)
        area((xm, WY + 2.8, z0 + 1.6), (xm, WY, z0 + 1.2), 2.4, 38, (.25, .9, .6))
    # ground: the step with the tagline, then the wet floor
    box((-17, -1.95, G - .60), (17, WY + .3, G), STEP, .05); box((-30, -27, G - .9), (30, -1.9, G - .60), CONC, 0)
    # the word
    LH = 1.53; a = at(950, 0, Y0).x; t = text("BREAK", BONE, LH, (a, Y0, G), .62, .022, 1.21); e = max((t.matrix_world @ Vector(c)).x for c in t.bound_box)
    t2 = text("WIT", RED, LH, (e + .10, Y0, G), .62, .022, 1.21); e2 = max((t2.matrix_world @ Vector(c)).x for c in t2.bound_box)
    s = text("ESCAPE.   THINK.   SURVIVE.", CHALKY, .23, (a, -2.0, G - .30), .02, .002, 1, 1.35); s.scale.x = (e2 - a) / (s.dimensions.x)
    print("WORD", a, e, e2, G)
    # his shadow
    from json import load; S = load(open(ASSETS + "/boss.json")); hx, hz = at(S["seat_px"], 0, Y0).x, G + LH + .02; u = S["k"] / 100; l, tp = hx - S["sx"] * u, hz + S["sy"] * u; y = Y0 - .16
    card(ASSETS + "/boss.png", (l, y, tp), (l + S["w"] * u, y, tp), (l + S["w"] * u, y, tp - S["h"] * u), (l, y, tp - S["h"] * u), camera=False)
    # overhead: pipes, wire, chains, the lamp over his seat
    for py, r in ((58, .26), (128, .13), (160, .07)): p = at(0, py, 1.3).z; tube([(-17, 1.3, p), (17, 1.3, p)], r, DARK)
    for px in range(120, 2560, 380):
        p = at(px, 58, 1.3); tube([(p.x - .12, 1.3, p.z), (p.x + .12, 1.3, p.z)], .33, STEEL); box((p.x - .1, 1.2, p.z - 1.0), (p.x + .1, 2.0, p.z + 1), DARK, .02)
    coil(-16, 16, .9, at(0, 212, .9).z, .42, .8)
    for px, py, r in ((205, 560, .17), (440, 400, .13), (2120, 430, .14), (2370, 590, .17), (1700, 330, .12)): p = at(px, 60, .8); chain(p, (p.x, .8, at(px, py, .8).z), r, STEEL)
    LX = at(1035, 0, -.6).x; lz = at(0, 372, -.6).z
    tube([(LX, -.6, lz + .35), (LX, -.6, lz + 9)], .035, DARK)
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=.75, radius2=.13, depth=.5); me = bpy.data.meshes.new("lamp"); bm.to_mesh(me); me.materials.append(DARK)
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new("lamp", me)); o.location = (LX, -.6, lz + .1); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .04
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=.17); me = bpy.data.meshes.new("bulb"); bm.to_mesh(me); me.materials.append(mat("bulb", (1, 1, 1), emit=(.86, .93, 1), strength=30)); link(bpy.data.objects.new("bulb", me)).location = (LX, -.6, lz - .08)
    spot((LX + .2, -2.6, lz + .1), (LX + 2.2, -1.0, G), 1500, (.90, .95, 1.0), 95, .22, .9)
    card(ASSETS + "/chalk.png", at(0, 0, WY - .24), at(2560, 0, WY - .24), at(2560, 1440, WY - .24), at(0, 1440, WY - .24), emit=.42, shadow=False)
    # on the floor
    for _ in range(150):
        f = random.random(); x = R(-13, 13); y = R(-14, -2.2); rock((x, y, G - .58), R(.03, .13) if f < .85 else R(.15, .3))
    for cx in (at(600, 0, 1).x, at(2230, 0, 1).x, at(420, 0, 1).x):
        for _ in range(26): rock((cx + random.gauss(0, .55), R(.6, 1.7), G + .03), R(.05, .26))
    bx_, by_ = 4.6, -8.0
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=.62); me = bpy.data.meshes.new("ball"); bm.to_mesh(me); me.materials.append(DARK)
    for p in me.polygons: p.use_smooth = True
    link(bpy.data.objects.new("ball", me)).location = (bx_, by_, G + .02)
    P = [Vector((bx_ - .6 - i * .5, by_ - .5 + .45 * sin(i * 1.1), G - .50)) for i in range(8)]
    for p, q in zip(P, P[1:]): chain(p, q, .115, STEEL)
    c = P[-1]; tube([c + Vector((cos(t) * .42 - .4, sin(t) * .42, .06)) for t in [k * 2 * pi / 40 for k in range(36)]], .075, STEEL)
    kx, ky = -4.4, -7.6; tube([(kx + cos(t) * .38, ky + sin(t) * .38, G - .55) for t in [k * 2 * pi / 30 for k in range(30)]], .035, BRASS, True)
    for a_ in (-.6, .1, .9):
        d = Vector((cos(a_), sin(a_), 0)); s_ = Vector((-d.y, d.x, 0)); q = Vector((kx, ky, G - .55)) + d * .4; tube([q + d * .16 + (d * cos(t) + s_ * sin(t)) * .15 for t in [k * pi / 8 for k in range(16)]], .04, BRASS, True)
        tube([q + d * .3, q + d * 1.05], .045, BRASS)
        for z_ in (.82, .98): tube([q + d * z_, q + d * z_ + s_ * .2], .04, BRASS)
    # light: moon through the window onto the floor, a cool key from the front left, a red alarm lamp by the gate
    wc = at(683, 680, WY); spot(wc + Vector((-3.4, 13, 9.5)), wc + Vector((1.2, -5, -3.6)), 21000, (.55, .74, 1.0), 40, .10, .3)
    area((-9, -13, 8), (0, 0, -.6), 5, 800, (.62, .76, 1.0)); area((10, -14, 5), (4, 0, 0), 6, 230, (.55, .66, 1.0))
    rp = at(1660, 440, 1.5); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=.2); me = bpy.data.meshes.new("alarm"); bm.to_mesh(me); me.materials.append(mat("alarm", (1, .05, .03), emit=(1, .03, .015), strength=14)); link(bpy.data.objects.new("alarm", me)).location = rp
    box(rp + Vector((-.28, .05, -.36)), rp + Vector((.28, .6, -.14)), DARK); 
    for q in (-1, 0, 1): tube([rp + Vector((q * .24, -.24, -.2)), rp + Vector((q * .24, -.24, .1)), rp + Vector((q * .1, -.1, .27))], .022, STEEL)
    d = bpy.data.lights.new("red", "POINT"); d.energy = 130; d.color = (1, .05, .03); d.shadow_soft_size = .2; link(bpy.data.objects.new("red", d)).location = rp + Vector((0, -.6, 0))


def build_logo():
    WY = 3.0; C = at(800, 700, WY); hw = 5.1
    # round-topped opening: blocks cut round it, then a ring of wedge stones
    holes = [(-hw - .5, -9.8, hw + .5, C.z)]
    for i in range(24):
        q = i * .25; r_ = hw + .5
        if q < r_: e = math.sqrt(r_ * r_ - q * q); holes.append((-e, C.z + q, e, C.z + q + .25))
    # one hole per course: the widest span it meets
    z = -9.9; one = []
    while z < 9.9:
        m = [h for h in holes if h[3] > z + .3 and h[1] < z + .8]
        if m: e = max(h[2] for h in m); one.append((-e, z + .03, e, z + 1.1 - .03))
        z += 1.1
    wall(-9.5, 9.5, -9.9, 9.9, WY, one, bh=1.1, lintel=False)
    n = 15
    def wedge(a0, a1, r0, r1, y0, y1, m, bev):
        v = [(cos(a) * r, y, sin(a) * r) for y in (y0, y1) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]
        me = bpy.data.meshes.new("wedge"); me.from_pydata(v, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(m); o = link(bpy.data.objects.new("wedge", me)); o.location = (0, 0, C.z)
        if bev: d = o.modifiers.new("b", "BEVEL"); d.width = bev; d.segments = 3
    for i in range(n):
        a0, a1 = pi * i / n, pi * (i + 1) / n
        wedge(a0 + .008, a1 - .008, hw - .05, hw + 1.0, WY - .24, WY + 1.1, random.choice(STONES), .07); wedge(a0, a1, hw, hw + 2.0, WY + .12, WY + 1.0, MORTAR, 0)
    for s in (-1, 1):
        z = C.z
        while z > -9.9: box((min(s * (hw - .05), s * (hw + .95)), WY - .2, z - 1.12), (max(s * (hw - .05), s * (hw + .95)), WY + 1.1, z - .03), random.choice(STONES), .07, .02); z -= 1.15
    card(ASSETS + "/sky_logo.png", at(-100, -100, 16), at(1700, -100, 16), at(1700, 1700, 16), at(-100, 1700, 16), emit=1.0, shadow=False)
    tower(at(1160, 760, 12), .62)
    area(at(800, 1700, 9), at(800, 900, 4), 6, 500, (.35, .6, 1.0))
    # the forced bars
    y = .3
    for s in (-1, 1):
        x = s * 3.2; P = []
        for i in range(121):
            t = i / 120; z = 9 - 18 * t; P.append((x + s * 2.35 * math.exp(-((z - .9) / 2.5) ** 2), y - .5 * math.exp(-((z - .9) / 2.5) ** 2), z))
        tube(P, .30, STEEL, res=10)
    coil(-9, 9, 1.4, at(0, 128, 1.4).z, .62, .5)
    for px, py in ((120, 620), (1500, 430)): p = at(px, -60, 1.6); chain(p, (p.x, 1.6, at(px, py, 1.6).z), .30, STEEL)
    area((-9, -13, 9), (0, 2, 1), 5, 2100, (.70, .82, 1.0)); area((9, -12, 2), (3, 2, 0), 5, 420, (.5, .66, 1.0))
    spot(at(1150, 300, 13), at(800, 900, -1), 9000, (.6, .78, 1.0), 70, .6)


(build_banner if BANNER else build_logo)()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .16, .30, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .10
c = bpy.data.cameras.new("c"); cam = link(bpy.data.objects.new("c", c)); cam.location = (0, Y0 - DIST, CAMZ); cam.rotation_euler = (pi / 2, 0, 0); sc.camera = cam
c.sensor_width = 36; c.lens = 36 * DIST / (max(RW, RH) / 100); c.shift_y = -CAMZ / (max(RW, RH) / 100); c.clip_end = 200
if not BANNER: c.dof.use_dof = True; c.dof.focus_distance = DIST + 1.5; c.dof.aperture_fstop = .55
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 8; sc.cycles.sample_clamp_indirect = 4
r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, int(SCALE * 100); r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; r.filepath = OUT
bpy.ops.render.render(write_still=True)
