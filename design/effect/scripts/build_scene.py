# -*- coding: utf-8 -*-
"""串口版 Blender source of truth: F4 geometry + one shared PCB -> GLB for Three.js.

一块 PCB / 一个 M12 开孔 / 三套互斥贴装：A 模拟传感器（M12-5）、B RS232（M12-4）、
C RS485（M12-4）。几何按 layout.json 生成，模式专属对象统一前缀 M_<id>_，
供页面按前缀切换可见性。器件坐标读 live PCB 实测中心，不再用示意位置。

  blender --background --python design/effect/scripts/build_scene.py
"""
import bpy
import bmesh
import json
import math
import os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))   # F4-serial/
RENDER = os.path.join(ROOT, "design", "render")
OUT = os.path.join(ROOT, "design", "effect")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(OUT, "layout.json"), encoding="utf-8") as f:
    L = json.load(f)


def opening(i):
    return next(o for o in L["openings"] if o["id"] == i)


def terminal(i):
    return next(t for t in L["terminals"] if t["id"] == i)


def mode(i):
    return next(m for m in L["modes"] if m["id"] == i)


BX0, BY0, BZ0, BT = 4.56, 33.70, 7.15, 1.6
BTOP = BZ0 + BT
XOP, XIP = 90.82, 87.44
XON, XIN = 0.32, 3.68
YOE = 133.2

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)


def imp(p, n):
    bpy.ops.wm.stl_import(filepath=p)
    o = bpy.context.selected_objects[0]
    o.name = n
    return o


shell = imp(os.path.join(RENDER, "shell_A.stl"), "Shell_F3-2")
lid = imp(os.path.join(RENDER, "lid.stl"), "Lid")
pcb = imp(os.path.join(RENDER, "board.stl"), "PCB")


def mat(n, rgb, rough=0.5, metal=0.0, alpha=1.0, emit=None, es=2.0):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, alpha)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    if alpha < 1:
        m.blend_method = "BLEND"
    return m


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[j:j + 2], 16) / 255 for j in (0, 2, 4))


M = dict(
    shell=mat("Shell_ABS", (0.58, 0.62, 0.66), 0.55),
    pcb=mat("PCB", (0.028, 0.165, 0.080), 0.36),
    steel=mat("Steel", (0.60, 0.62, 0.66), 0.26, 1.0),
    brass=mat("Brass", (0.88, 0.70, 0.30), 0.24, 1.0),
    black=mat("Rubber", (0.045, 0.045, 0.05), 0.62),
    sili=mat("Silicone", (0.09, 0.09, 0.10), 0.50),
    chip=mat("Chip", (0.04, 0.04, 0.048), 0.42),
    chipA=mat("Chip_A_sim", (0.10, 0.28, 0.16), 0.42),
    chipB=mat("Chip_B_232", (0.12, 0.20, 0.40), 0.42),
    chipC=mat("Chip_C_485", (0.38, 0.20, 0.08), 0.42),
    wire=mat("Wire", (0.07, 0.07, 0.08), 0.55),
    term=mat("Terminal", (0.13, 0.14, 0.16), 0.5),
    pin=mat("TermPin", (0.82, 0.80, 0.62), 0.3, 1.0),
)
shell.data.materials.clear(); shell.data.materials.append(M["shell"])
lid.data.materials.clear(); lid.data.materials.append(M["shell"])
pcb.data.materials.clear(); pcb.data.materials.append(M["pcb"])


def rot_for(d):
    d = Vector(d).normalized()
    if d.x > 0.9: return (0, 0, 0)
    if d.x < -0.9: return (0, 0, math.pi)
    if d.y > 0.9: return (0, 0, math.pi / 2)
    if d.y < -0.9: return (0, 0, -math.pi / 2)
    if d.z > 0.9: return (0, -math.pi / 2, 0)
    return (0, math.pi / 2, 0)


def revolve(name, prof, m, d=(1, 0, 0), loc=(0, 0, 0), seg=64, smooth=True):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    rings = []
    for t, r in prof:
        if r <= 1e-6:
            rings.append(("p", bm.verts.new((t, 0, 0))))
        else:
            rings.append(("r", [bm.verts.new((t, r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg))) for i in range(seg)]))
    for k in range(len(rings) - 1):
        a, b2 = rings[k], rings[k + 1]
        if a[0] == "r" and b2[0] == "r":
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((a[1][i], a[1][j], b2[1][j], b2[1][i]))
        elif a[0] == "p" and b2[0] == "r":
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((a[1], b2[1][i], b2[1][j]))
        elif a[0] == "r" and b2[0] == "p":
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((a[1][i], a[1][j], b2[1]))
    if rings[0][0] == "r": bm.faces.new(list(reversed(rings[0][1])))
    if rings[-1][0] == "r": bm.faces.new(rings[-1][1])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    ob.data.materials.append(m)
    if smooth:
        for pg in me.polygons: pg.use_smooth = True
    ob.location = Vector(loc)
    ob.rotation_euler = rot_for(d)
    return ob


def flush(ob):
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.select_set(False)


def cut(target, cutter):
    flush(target); flush(cutter)
    md = target.modifiers.new("b", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def cylr(name, r, t0, t1, m, d=(1, 0, 0), loc=(0, 0, 0), seg=48):
    return revolve(name, [(t0, 0), (t0, r), (t1, r), (t1, 0)], m, d, loc, seg=seg, smooth=False)


def torus(name, dia, tube, m, loc, d=(1, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=dia / 2, minor_radius=tube,
                                     major_segments=40, minor_segments=10, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    dd = Vector(d).normalized()
    if dd.x > 0.9: o.rotation_euler = (0, math.pi / 2, 0)
    elif dd.y > 0.9: o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def cube(name, c, s, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.object
    o.name = name
    o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    return o


def cable(name, pts, rad=1.3, m=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 4; cu.resolution_u = 18
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = Vector(p); bp.handle_left_type = "AUTO"; bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m or M["black"])
    return ob


# ---------------- 开孔高亮圈（效果图的主角：5 个孔的位置） ----------------
for o in L["openings"]:
    hm = mat("HoleRing_" + o["id"], rgb(o["color"]), 0.35, 0.15, 1.0,
             emit=tuple(v * 0.5 for v in rgb(o["color"])), es=0.6)
    dia = o["flangeDia"] + 2.0
    if o["face"] == "+X":
        torus("HOLE_" + o["id"], dia, 0.55, hm, (XOP + 0.9, o["y"], o["z"]), (1, 0, 0))
    elif o["face"] == "-X":
        torus("HOLE_" + o["id"], dia, 0.55, hm, (XON - 0.9, o["y"], o["z"]), (-1, 0, 0))
    else:
        torus("HOLE_" + o["id"], dia, 0.55, hm, (o["x"], YOE + 0.9, o["z"]), (0, 1, 0))

# ---------------- 防水 Type-C（+X，与 M12 同列） ----------------
ty, tz = opening("H2")["y"], opening("H2")["z"]
D = (1, 0, 0); LOC = (XOP, ty, tz)
prof = [(0, 0), (0, 9.4), (1.4, 9.4), (1.8, 8.0)]
t = 1.8
for i in range(10):
    prof += [(t + 0.28, 7.45), (t + 0.60, 7.05)]; t += 0.60
prof += [(t, 7.05), (t, 0)]
tcb = revolve("tc_body", prof, M["steel"], D, LOC)
cut(tcb, cube("slotC", (XOP + 4.2, ty, tz), (13.0, 8.6, 3.3), M["black"]))
torus("tc_or", 18.0, 0.6, M["black"], (XOP + 0.55, ty, tz))
cube("tc_in", (XIP, ty, tz), (12.0, 8.4, 3.1), M["black"])

# ---------------- 透气阀（+Y） ----------------
vx, vz = 45.5, 25.0
D = (0, 1, 0); LOC = (vx, YOE, vz)
vn = revolve("vent_n", [(0, 0), (0, 7.0), (3.6, 7.0), (3.6, 0)], M["steel"], D, LOC, seg=6)
cut(vn, cylr("vb", 4.6, -0.5, 4.2, M["black"], D, LOC, seg=32))
revolve("vent_dome", [(3.6, 5.4), (4.1, 5.1), (5.0, 4.2), (5.5, 2.8), (5.6, 0)], M["black"], D, LOC, seg=40)
revolve("vent_bd", [(0, 0), (0, 4.6), (-3.2, 4.6), (-3.2, 0)], M["black"], D, LOC, seg=32)
torus("vent_or", 12.6, 0.45, M["sili"], (vx, YOE + 0.08, vz), D)

# ---------------- 面板灯（-X，Z22） ----------------
def panel_led(hole_id, lens_m, tag, cols):
    o = opening(hole_id)
    y, z = o["y"], o["z"]
    holder = revolve("pl_holder_" + tag,
                     [(0, 0), (0, 4.7), (2.8, 4.7), (2.8, 3.4), (-2.6, 3.4), (-2.6, 0)],
                     M["steel"], (-1, 0, 0), (XON, y, z), seg=40)
    cut(holder, cylr("pl_bore_" + tag, 2.6, -3.4, 3.4, M["black"],
                     (-1, 0, 0), (XON, y, z), seg=40))
    torus("pl_or_" + tag, 9.0, 0.7, M["sili"], (XON - 0.7, y, z), (-1, 0, 0))
    revolve("pl_nut_" + tag, [(0, 0), (0, 4.2), (2.0, 4.2), (2.0, 0)],
            M["steel"], (1, 0, 0), (XIN + 0.2, y, z), seg=6)
    revolve("pl_lens_" + tag,
            [(0.4, 0), (0.4, 2.5), (1.3, 2.5), (2.3, 1.9), (2.9, 1.0), (3.1, 0)],
            lens_m, (-1, 0, 0), (XON + 0.6, y, z), seg=40)
    padx = BX0 + 2.5
    n = len(cols)
    for k, col in enumerate(cols):
        off = (k - (n - 1) / 2.0) * 2.54
        wm = mat("pl_wire_%s_%d" % (tag, k), rgb(col), 0.55)
        cube("pl_pad_%s_%d" % (tag, k), (padx, y + off, BTOP + 0.3), (1.6, 1.6, 0.6), M["pin"])
        cable("pl_wire_%s_%d" % (tag, k),
              [(padx, y + off, BTOP + 0.8), (padx - 1.5, y + off, 14.0),
               (XIN + 2.5, y + off * 0.4, z - 1.0)], 0.45, wm)


LMG = mat("PanelLens_G", (0.08, 0.78, 0.22), 0.25, 0, 1.0, (0.08, 0.78, 0.22), 0.8)
LMA = mat("PanelLens_A", (1.00, 0.42, 0.05), 0.25, 0, 1.0, (1.00, 0.42, 0.05), 0.8)
panel_led("H3", LMG, "G", ["#e53e3e", "#38a169", "#1a202c"])
panel_led("H4", LMA, "A", ["#dd6b20", "#1a202c"])

# ---------------- 板上公共器件（三版本都贴） ----------------
def onb(nm, bx, by, w, d, h, m):
    return cube(nm, (BX0 + bx, BY0 + by, BTOP + h / 2), (w, d, h), m)


def comp(cid, m, h=None):
    p = next(c for c in L["components"] if c["id"] == cid)
    x, y = p["boardPos"]
    w, d, dh = p["size"]
    onb(cid, x, y, w, d, h or dh, m)


for cid in ["U5", "U7", "U8", "D1", "D2", "SW1", "SW2", "J4"]:
    comp(cid, M["chip"])
# 天线朝 −Y 的示意片
onb("ANT_keepout_hint", 27.94, 8.0, 16.0, 1.0, 0.3, M["chip"])

# ---------------- 共用螺丝端子 J2(5P) / J3(6P) ----------------
def screw_terminal(name, bx, by, n):
    PITCH = 3.5
    cx, cy = BX0 + bx, BY0 + by
    Lp = (n - 1) * PITCH + 3.0; W = 8.0; H = 9.5; base = BTOP
    cube(name + "_base", (cx, cy, base + H / 2), (W, Lp, H), M["term"])
    ys = [cy - ((n - 1) * PITCH) / 2 + i * PITCH for i in range(n)]
    for i, y in enumerate(ys):
        cube(name + "_c%d" % i, (cx, y, base + H + 0.4), (W - 1.5, 2.6, 0.8), M["pin"])
        revolve(name + "_s%d" % i, [(0, 0), (0, 1.4), (0.4, 1.4), (0.4, 1.1), (0.4, 0)],
                M["steel"], (0, 0, 1), (cx, y, base + H + 0.8), seg=12)
        revolve(name + "_e%d" % i, [(0, 0), (0, 1.05), (0.35, 1.05), (0.35, 0)],
                M["black"], (1, 0, 0), (cx + W / 2 - 0.32, y, base + H - 2.6), seg=12)
    return ys, cx


t2 = terminal("J2"); t3 = terminal("J3")
j2ys, j2x = screw_terminal("J2", *t2["boardPos"], 5)
j3ys, j3x = screw_terminal("J3", *t3["boardPos"], 6)


def fan(name, ys, x_term, hole_y, cols, ids, entry="+X", hole_x=None):
    hy = BY0 + hole_y
    zc = BTOP + 9.5 - 2.6
    hx = XIP - 1 if hole_x is None else hole_x
    for k, (i, col) in enumerate(zip(ids, cols)):
        y = ys[i]
        wm = mat("wc_%s_%d" % (name, k), rgb(col), 0.55)
        xt = x_term + (4.0 if entry == "+X" else -4.0)
        near = hx + (4.0 if hx > 50 else -4.0)
        cable("%s_w%d" % (name, k),
              [(xt, y, zc), ((xt + hx) / 2, (y + hy) / 2, 15.5),
               (near, hy, 17.0), (hx, hy, 21.0 if hx < 50 else 20.0)], 0.9, wm)


USB_COLORS = ["#e53e3e", "#1a202c", "#48bb78", "#ecc94b", "#ed8936", "#4299e1"]
fan("USB", j3ys, j3x, opening("H2")["y"] - BY0, USB_COLORS, list(range(6)),
    entry="+X", hole_x=XIP - 6)

# ---------------- 模式专属对象（统一 M_<id>_ 前缀） ----------------
mode_objs = {"A": [], "B": [], "C": []}


def add(ob, mid):
    mode_objs[mid].append(ob)
    return ob


def m12_port(md):
    """同一 Ø12.2 孔，针数随版本物理防呆；外部护套线颜色随版本。"""
    mid = md["id"]
    tag = "M_" + mid
    my, mz = opening("H1")["y"], opening("H1")["z"]
    D = (1, 0, 0); LOC = (XOP, my, mz)
    prof = [(0, 0), (0, 8.5), (1.4, 8.5), (1.8, 7.0)]
    t = 1.8
    for i in range(9):
        prof += [(t + 0.28, 6.45), (t + 0.60, 6.05)]; t += 0.60
    prof += [(t, 6.05), (t, 0)]
    steel = mat(tag + "_steel", (0.60, 0.62, 0.66), 0.26, 1.0)
    rubber = mat(tag + "_rubber", (0.045, 0.045, 0.05), 0.62)
    body = add(revolve(tag + "_m12_body", prof, steel, D, LOC), mid)
    cut(body, cylr(tag + "_m12_bore", 5.15, -1.0, t + 0.5, rubber, D, LOC))
    add(torus(tag + "_m12_or", 16.0, 0.55, rubber, (XOP + 0.55, my, mz)), mid)
    add(cylr(tag + "_m12_seat", 5.0, 1.0, 1.6, rubber, D, LOC, seg=40), mid)
    add(revolve(tag + "_m12_inner",
                [(0, 0), (0, 5.2), (8.0, 5.2), (9.0, 3.6), (9.0, 0)],
                rubber, (-1, 0, 0), (XIP, my, mz), seg=40), mid)
    add(revolve(tag + "_m12_nut",
                [(0, 0), (0, 7.4), (3.4, 7.4), (3.4, 0)],
                steel, (-1, 0, 0), (XIP - 0.2, my, mz), seg=6), mid)
    pins = md["pins"]
    for i in range(pins):
        a = 2 * math.pi * i / pins + math.pi / 2
        add(revolve(tag + "_pin%d" % i,
                    [(0, 0), (0.05, 0.40), (-2.6, 0.40), (-2.6, 0)],
                    M["brass"], D, (XOP + 2.2, my + 3.0 * math.cos(a), mz + 3.0 * math.sin(a)), seg=10), mid)
    cm = mat(tag + "_cable", rgb(md["cableColor"]), 0.6)
    add(cable(tag + "_field_cable",
              [(XOP + 1.0, my, mz), (XOP + 14, my - 3, mz - 8),
               (XOP + 26, my - 8, mz - 16)], 2.6, cm), mid)
    # 线束：A 全 5 脚；B/C 只接 J2.2–5（J2.1 3V3_A 留空）
    ids = [p - 1 for p in md["j2Pins"]]
    cols = md["wireColors"][:len(ids)]
    fan(tag + "_HARNESS", j2ys, j2x, my - BY0, cols, ids, entry="+X")
    # 把本模式线束对象也收进模式组
    for ob in list(bpy.data.objects):
        if ob.name.startswith(tag + "_HARNESS_w") and ob not in mode_objs[mid]:
            mode_objs[mid].append(ob)


CHIP_MAT = {"A": M["chipA"], "B": M["chipB"], "C": M["chipC"]}
for md in L["modes"]:
    mid = md["id"]
    m12_port(md)
    for c in L["components"]:
        if c["variant"] != mid:
            continue
        x, y = c["boardPos"]
        w, d, h = c["size"]
        add(onb("M_" + mid + "_" + c["id"], x, y, w, d, h, CHIP_MAT[mid]), mid)

# ---------------- 导出 GLB（导出时所有模式均可见，页面按前缀切换） ----------------
for ob in list(bpy.data.objects):
    if ob.type == "MESH" and ob.data.polygons:
        for pg in ob.data.polygons:
            pg.use_smooth = True

outp = os.path.join(OUT, "scene.glb")
bpy.ops.export_scene.gltf(filepath=outp, export_format="GLB",
                          export_cameras=False, export_lights=False, export_apply=True)
print("EXPORTED", outp, os.path.getsize(outp), flush=True)

# ---------------- 三张预览（A/B/C 各一张，沿用历史文件名） ----------------
sc = bpy.context.scene
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.60, 0.63, 0.68, 1)
bg.inputs[1].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=1800, location=(45, 75, -0.05))
g = bpy.context.object; g.name = "Ground"
g.data.materials.append(mat("Ground", (0.30, 0.32, 0.35), 0.75))


def area(loc, e, s):
    bpy.ops.object.light_add(type="AREA", location=loc)
    o = bpy.context.object; o.data.energy = e; o.data.size = s
    o.rotation_euler = (Vector((45, 75, 20)) - o.location).to_track_quat("-Z", "Y").to_euler()


area((300, 260, 330), 200000, 300); area((-250, 300, 260), 100000, 260)
area((80, -260, 200), 66000, 240); area((250, 75, 80), 44000, 190)
try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 1400; sc.render.resolution_y = 1000
sc.view_settings.exposure = 0.55
try:
    sc.view_settings.view_transform = "AgX"
except Exception:
    pass
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 52
cam.location = (300, 260, 240)
cam.rotation_euler = (Vector((45, 75, 23)) - cam.location).to_track_quat("-Z", "Y").to_euler()

lid.hide_render = True
shots = os.path.join(OUT, "renders")
os.makedirs(shots, exist_ok=True)
FILES = {"A": "glb-sensor.png", "B": "glb-rs232.png", "C": "glb-rs485.png"}
for md in L["modes"]:
    mid = md["id"]
    for other, objs in mode_objs.items():
        for ob in objs:
            ob.hide_render = (other != mid)
    sc.render.filepath = os.path.join(shots, FILES[mid])
    bpy.ops.render.render(write_still=True)
    print("RENDERED", mid, FILES[mid], flush=True)

print("DONE", flush=True)
