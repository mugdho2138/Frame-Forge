"""The solid things of the thumbnails (gun, number, price tag, order card), rendered in Cycles on nothing.
   blender -b --factory-startup --python thumb_props.py -- A|A2|B|C OUT.png SCALE SAMPLES ASSETS_DIR     (needs SABLE)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
KIND = a[0]
sys.argv = ["world3d", "banner", os.path.abspath(a[1]), a[2], a[3], os.path.abspath(a[4])]
FONT = os.path.join(HERE, "..", "..", "video-2", "code", "fonts", "Anton-Regular.ttf").replace("\\", "/")
src = open(os.environ["SABLE"] + "/stickman/sable/world3d.py", encoding="utf8").read().split("# ── the two pictures ──")[0]
exec(src.replace("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", FONT))
from mathutils import Euler, Matrix                                                       # noqa: E402

RW, RH, Y0, DIST, CAMZ = 1080, 1920, 0.0, 26.0, 0.0
IVORY = mat("ivory", (.95, .93, .89), .32, bump=((40, .08, .004),))
RUBY = mat("ruby", (.66, .010, .008), .45, bump=((40, .08, .004),))
GUNM = mat("gun metal", (.085, .095, .12), .30, .85, bump=((60, .12, .003),))
SLIDE = mat("slide", (.20, .22, .26), .26, .9, bump=((50, .12, .003),))
BLK = mat("black", (.012, .013, .016), .5, bump=((30, .3, .01),))
HOLE = mat("hole", (.001, .001, .001), 1)
PAPER_ = mat("tag paper", (.60, .60, .61), .7, bump=((30, .15, .006),))
CORD = mat("cord", (.60, .03, .02), .8, bump=((60, .5, .01),))


def word(s, m, x0, x1, y1, y, depth=.6, bev=.02, gap=1.07):
    """Letters from x0 to x1 (pixels), their foot at y1, in their own proportions."""
    p, q = at(x0, y1, y), at(x1, y1, y)
    o = text(s, m, 1.0, (0, y, 0), depth, bev)
    o.data.space_character = gap
    bpy.context.view_layer.update()
    k = (q.x - p.x) / o.dimensions.x
    o.data.size *= k
    bpy.context.view_layer.update()
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]
    o.location.x += p.x - min(v.x for v in c)
    o.location.z += p.z - min(v.z for v in c)
    return o


def plate(P, y0, y1, m, bev=.04):
    """An outline in x, z made into a plate from depth y0 to y1."""
    import bmesh
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in P])
    g = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[e for e in g["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("plate")
    bm.to_mesh(me)
    me.materials.append(m)
    o = link(bpy.data.objects.new("plate", me))
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = bev, 3, "ANGLE"
    for q in me.polygons:
        q.use_smooth = False
    return o


def rod(x0, x1, z, r, m, seg=64, bev=.03):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=x1 - x0, matrix=Matrix.Translation(((x0 + x1) / 2, 0, z)) @ Euler((0, pi / 2, 0)).to_matrix().to_4x4())
    me = bpy.data.meshes.new("rod")
    bm.to_mesh(me)
    me.materials.append(m)
    o = link(bpy.data.objects.new("rod", me))
    for q in me.polygons:
        q.use_smooth = len(q.vertices) < 6
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = bev, 3, "ANGLE"
    return o


def gun(loc, rot, k):
    """A silenced pistol, barrel along +x, its middle near the trigger."""
    o = [plate([(-2.62, .02), (1.2, .02), (1.2, .74), (-2.45, .74), (-2.62, .60)], -.31, .31, SLIDE, .07)]
    o += [plate([(-2.35, -.36), (.95, -.36), (1.12, -.2), (1.12, .03), (-2.55, .03)], -.26, .26, GUNM, .05)]
    o += [plate([(-2.45, -.05), (-1.12, -.05), (-1.18, -.7), (-1.52, -2.12), (-2.78, -2.02), (-2.42, -.75)], -.29, .29, GUNM, .09)]
    o += [plate([(-2.22, -.42), (-1.30, -.42), (-1.34, -.75), (-1.62, -1.85), (-2.52, -1.78), (-2.24, -.8)], -.335, .335, BLK, .05)]
    o += [plate([(-2.84, -2.02), (-1.46, -2.12), (-1.44, -2.28), (-2.86, -2.18)], -.31, .31, BLK, .04)]
    for i in range(7):
        o.append(box((-2.32 + i * .13, -.325, .10), (-2.27 + i * .13, .325, .66), BLK, .01))
    o += [box((-.95, -.322, .36), (.10, .0, .69), BLK, .03), box((-2.4, -.09, .72), (-2.15, .09, .88), BLK, .02), box((.9, -.05, .72), (1.08, .05, .86), BLK, .02)]
    o += [tube([(-1.15, 0, -.34), (-1.12, 0, -.80), (-.92, 0, -1.0), (-.45, 0, -1.02), (-.10, 0, -.86), (.02, 0, -.34)], .085, GUNM)]
    o += [tube([(-.72, 0, -.30), (-.62, 0, -.55), (-.68, 0, -.82)], .07, SLIDE), rod(1.15, 1.45, .40, .25, SLIDE), rod(1.42, 4.9, .40, .40, GUNM, bev=.06)]
    o += [rod(x, x + .07, .40, .412, BLK, bev=.01) for x in (1.62, 1.76, 1.90, 4.45, 4.59)] + [rod(4.86, 4.915, .40, .17, HOLE, bev=.005)]
    e = link(bpy.data.objects.new("gun", None))
    for q in o:
        q.parent = e
    e.location, e.rotation_euler, e.scale = loc, rot, (k, k, k)
    return e


def lamps(front=900, red=1500, blue=1700, top=700):
    area((-1, -13, 5), (0, 0, 0), 6, front, (1.0, .97, .92))
    area((-9, -5, 1), (0, 0, 0), 4, red, (1, .10, .07))
    area((9, -4, 3), (0, 0, 0), 4, blue, (.40, .64, 1))
    area((0, -3, 11), (0, 0, 0), 4, top, (1, .94, .86))


def A():
    """the number under the lamp"""
    word("$1,000,000", IVORY, 70, 1010, 462, 0, .8)
    lamps(210, 1100, 900, 260)


def A2():
    """the gun lying on the table, seen from the chair"""
    gun(at(500, 1362, 0), (radians(-50), radians(3), radians(-13)), .92)
    lamps(500, 2100, 1900, 1500)


def B():
    """the silencer comes in at his head; the price hangs from it"""
    g = gun(at(1040, 440, 0), (0, radians(14), radians(180 - 44)), 1.12)
    bpy.context.view_layer.update()
    G = g.matrix_world
    P = [(-1.95, -2.65), (1.95, -2.65), (1.95, 1.55), (1.05, 2.5), (-1.05, 2.5), (-1.95, 1.55)]
    e = link(bpy.data.objects.new("tag", None))
    o = [plate(P, -.09, .09, PAPER_, .05)]
    r = [(cos(i / 32 * 2 * pi) * .30, -.10, 1.92 + sin(i / 32 * 2 * pi) * .30) for i in range(32)]
    o += [tube(r, .085, STEEL, True)]
    import bmesh
    h = rod(-.02, .02, 0, .27, HOLE)
    h.rotation_euler, h.location = (0, 0, pi / 2), (0, -.09, 1.92)
    o += [h]
    for s, m, w, foot, d in (("$1", RUBY, 2.55, -1.18, .34), ("MILLION", BLK, 3.3, -2.32, .20)):
        t = text(s, m, 1.0, (0, -.09, 0), d, .025)
        t.data.space_character = 1.06
        bpy.context.view_layer.update()
        t.data.size *= w / t.dimensions.x
        bpy.context.view_layer.update()
        c = [t.matrix_world @ Vector(v) for v in t.bound_box]
        t.location.x -= (max(v.x for v in c) + min(v.x for v in c)) / 2
        t.location.z += foot - min(v.z for v in c)
        o.append(t)
    for q in o:
        q.parent = e
    k = G @ Vector((3.04, 0, .40))
    c = Vector((k.x + .04, -1.3, at(0, 1130, -1.3).z))
    e.location, e.rotation_euler = c, (radians(4), radians(4), radians(-8))
    bpy.context.view_layer.update()
    n = lambda *v: e.matrix_world @ Vector(v)
    for d in (-.09, .09):
        tube([n(d, -.05, 1.90), n(d, -.27, 2.15), n(d, -.27, 2.70), k + Vector((d, -.42, -.30))], .045, CORD)
    for i in range(3):
        u = [G @ Vector((2.94 + i * .10, cos(j / 24 * 2 * pi) * .455, .40 + sin(j / 24 * 2 * pi) * .455)) for j in range(24)]
        tube(u, .05, CORD, True)
    lamps(1000, 2000, 2100, 1700)


def C():
    """the order: his own face and the price"""
    n, w, h = 24, 7.6, 8.6
    v = [((i / n - .5) * w, -.35 * cos((i / n - .5) * pi), (j / n - .5) * h) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new("card")
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new(name="u")
    for l in me.loops:
        q = v[l.vertex_index]
        uv.data[l.index].uv = (q[0] / w + .5, q[2] / h + .5)
    m = mat("card", (1, 1, 1), .55, bump=((25, .12, .006),))
    t = m.node_tree
    im = t.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(ASSETS + "/card.png")
    t.links.new(im.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(m)
    for q in me.polygons:
        q.use_smooth = True
    o = link(bpy.data.objects.new("card", me))
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = .06
    o.location, o.rotation_euler = at(540, 1065, 0), (radians(-6), radians(-3), 0)
    bpy.context.view_layer.update()
    g = lambda x, y, z: o.matrix_world @ Vector((x, y, z))                                # a steel paper clip at the top
    c = [(-.22, 4.0), (-.22, 5.35), (0, 5.55), (.22, 5.35), (.22, 3.75), (.0, 3.5), (-.36, 3.75), (-.36, 5.2)]
    tube([g(x - 2.2, -.40, z - .8) for x, z in c], .05, STEEL)
    lamps(1000, 900, 1100, 700)


{"A": A, "A2": A2, "B": B, "C": C}[KIND]()
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.16, .19, .28, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .55
c = bpy.data.cameras.new("c")
cam = link(bpy.data.objects.new("c", c))
cam.location, cam.rotation_euler, sc.camera = (0, Y0 - DIST, CAMZ), (pi / 2, 0, 0), cam
c.sensor_width, c.lens, c.clip_end = 36, 36 * DIST / (RH / 100), 300
r = sc.render
r.engine, r.film_transparent = "CYCLES", True
y = sc.cycles
y.samples, y.use_adaptive_sampling, y.adaptive_threshold, y.use_denoising, y.max_bounces = SPP, True, .03, True, 5
r.threads_mode, r.threads = "FIXED", int(os.environ.get("TH", "4"))
r.resolution_x, r.resolution_y, r.resolution_percentage = RW, RH, int(SCALE * 100)
r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "PNG", "RGBA", "16"
sc.view_settings.view_transform = "Standard"
r.filepath = OUT
bpy.ops.render.render(write_still=True)
