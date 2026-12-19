# -*- coding: utf-8 -*-
"""香水瓶三视图（正视图/侧视图/俯视图）—— Blender 4.4 后台脚本
用法: blender --background --python build_perfume.py -- OUT.png RES_X RES_Y SAMPLES [recess=1|0]
三个视图分别以瓶体位于原点渲染（布光完全一致），再用 numpy 拼版。
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

MM = 0.001
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else r"C:\Users\ZHCzh\WorkBuddy\2026-12-08-22-03-19\perfume_3view.png"
RES_X = int(argv[1]) if len(argv) > 1 else 2400
RES_Y = int(argv[2]) if len(argv) > 2 else 1350
SAMPLES = int(argv[3]) if len(argv) > 3 else 320
USE_RECESS = (argv[4] != "0") if len(argv) > 4 else True

# ------------------------------------------------------------------ 参数 (mm)
Z_SH = 62.3          # 瓶身最宽处高度
B_SH = 11.1          # 肩部椭圆竖向半轴
A_SHX = 23.9         # 肩部椭圆横向（X）半径
A_SHY = 8.9          # 肩部椭圆横向（Y）半径
R_PLAN = 17.0        # 俯视圆角半径
S_BASE = 15.0        # 底座切角尺寸
N_ARC = 16           # 每个圆角的分段数

HW_C, HD_C, R_C = 26.5, 9.75, 7.0   # 液腔半宽/半深/圆角
Z_CB, H_C = 15.1, 14.0              # 液腔底高 / 底部椭球高
Z_CT, FT = 68.5, 2.5                # 液腔顶 / 顶部圆角
Z_LIQ = 66.0                        # 液面
GAP = 0.15                          # 液体与腔壁间隙
# 液体颜色：顶(液面) → 底(腔底) 渐变
LIQ_VOL_COLOR = (0.89, 0.47, 0.05)  # 体积吸收色
LIQ_SURF_TOP = (0.980, 0.760, 0.500)
LIQ_SURF_BOT = (1.00, 0.860, 0.680)
LIQ_DENS_TOP = 60.0
LIQ_DENS_BOT = 34.0

COLLAR_R = 11.1
Z_COL0, Z_COL1 = 73.3, 82.8
CAP_PROFILE = [(83.0, 13.2), (83.4, 13.6), (84.5, 13.65), (85.5, 13.9), (86.5, 14.3), (88.0, 15.0),
               (89.5, 15.95), (91.1, 16.85), (92.6, 17.6), (94.1, 18.5), (95.6, 19.45), (97.0, 20.3),
               (97.9, 20.35), (101.7, 14.72), (102.0, 14.4)]

FRAME_W = 258.0     # 画面宽（mm）
FRAME_H = FRAME_W * RES_Y / RES_X
Z_FRAME_C = 46.8    # 画面中心高度
VIEW_DX = 77.4      # 视图中心间距
CUT_MM = 31.0       # 拼版切缝位置（世界坐标 x=±CUT_MM）


# ------------------------------------------------------------------ 工具
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(x, a, b):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def rounded_rect_section(hw, hd, r, n, k=1.0):
    """圆角矩形截面（逆时针）。k=0 时圆角退化为 45° 直线切角，k=1 为圆弧。"""
    r = min(r, hw, hd)
    pts = []
    for sx, sy, a0 in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        cx, cy = sx * (hw - r), sy * (hd - r)
        a_s, a_e = math.radians(a0), math.radians(a0 + 90.0)
        p0 = (cx + r * math.cos(a_s), cy + r * math.sin(a_s))
        p1 = (cx + r * math.cos(a_e), cy + r * math.sin(a_e))
        for i in range(n + 1):
            t = i / n
            ang = a_s + (a_e - a_s) * t
            ax, ay = cx + r * math.cos(ang), cy + r * math.sin(ang)
            lx, ly = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            pts.append(((1 - k) * lx + k * ax, (1 - k) * ly + k * ay))
    return pts


def loft(rings, cap_bottom=True, cap_top=True, flip=False):
    n = len(rings[0])
    verts, faces = [], []
    for ring in rings:
        verts.extend(ring)
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            c, d = (i + 1) * n + (j + 1) % n, (i + 1) * n + j
            faces.append((d, c, b, a) if flip else (a, b, c, d))
    if cap_bottom:
        f = tuple(reversed(range(n)))
        faces.append(tuple(reversed(f)) if flip else f)
    if cap_top:
        f = tuple(range((len(rings) - 1) * n, len(rings) * n))
        faces.append(tuple(reversed(f)) if flip else f)
    return verts, faces


def revolve(profile, nseg):
    verts, faces, ridx = [], [], []
    for (r, z) in profile:
        if r < 1e-6:
            ridx.append([len(verts)])
            verts.append((0.0, 0.0, z))
        else:
            idx = []
            for j in range(nseg):
                a = 2 * math.pi * j / nseg
                idx.append(len(verts))
                verts.append((r * math.cos(a), r * math.sin(a), z))
            ridx.append(idx)
    for i in range(len(profile) - 1):
        A, B = ridx[i], ridx[i + 1]
        if len(A) == 1 and len(B) == 1:
            continue
        for j in range(nseg):
            j2 = (j + 1) % nseg
            if len(A) == 1:
                faces.append((A[0], B[j2], B[j]))
            elif len(B) == 1:
                faces.append((A[j], A[j2], B[0]))
            else:
                faces.append((A[j], A[j2], B[j2], B[j]))
    return verts, faces


def make_obj(name, verts, faces, mat, sharp_deg=20.0, scale=MM):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x * scale, y * scale, z * scale) for (x, y, z) in verts], [], faces)
    me.validate()
    me.update()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp_deg))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


# ------------------------------------------------------------------ 瓶身轮廓
def body_hw(z):
    if z <= Z_SH:
        v = 35.0 - 4.1 * ((Z_SH - z) / Z_SH) ** 2.5
    else:
        t = clamp((z - Z_SH) / B_SH)
        v = 35.0 - A_SHX * (1 - math.sqrt(max(0.0, 1 - t * t)))
    if z < 3.0:
        v -= (3.0 - z) * 1.0
    return v


def body_hd(z):
    if z <= Z_SH:
        v = 20.0 - 0.6 * ((Z_SH - z) / Z_SH) ** 2.5
    else:
        t = clamp((z - Z_SH) / B_SH)
        v = 20.0 - A_SHY * (1 - math.sqrt(max(0.0, 1 - t * t)))
    if z < 3.0:
        v -= (3.0 - z) * 1.0
    return v


def body_section(z):
    hw, hd = body_hw(z), body_hd(z)
    r = min(R_PLAN, hd * (0.93 + 0.07 * clamp((z - Z_SH) / B_SH)))
    k = smoothstep(z, 13.0, 24.0)
    s = S_BASE + (r - S_BASE) * smoothstep(z, 13.0, 24.0)
    return rounded_rect_section(hw, hd, s, N_ARC, k)


def cavity_section(z, inset=0.0):
    hw, hd, r = HW_C - inset, HD_C - inset, R_C - inset
    zc = Z_CB + inset
    if z < zc + H_C:
        phi = math.acos(clamp(1 - (z - zc) / H_C, -1.0, 1.0))
        s = math.sin(phi)
        hw, hd, r = hw * s, hd * s, r * s
    elif z > Z_CT - FT:
        dz = z - (Z_CT - FT)
        sh = FT - math.sqrt(max(0.0, FT * FT - dz * dz))
        hw, hd, r = hw - sh, hd - sh, max(0.4, r - sh)
    return rounded_rect_section(hw, hd, r, N_ARC, 1.0)


# ------------------------------------------------------------------ 材质
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def mat_glass():
    m, nt, out = new_mat("CrystalGlass")
    g = nt.nodes.new("ShaderNodeBsdfGlass")
    g.inputs["Color"].default_value = (0.985, 0.99, 1.0, 1)
    g.inputs["Roughness"].default_value = 0.0
    g.inputs["IOR"].default_value = 1.55
    nt.links.new(g.outputs[0], out.inputs["Surface"])
    return m


def mat_liquid():
    """琥珀香水：表面透射色 + 体积吸收。
    表面色与吸收密度都随瓶身高度渐变 —— 底部更薄更亮更白，顶部更浓，
    还原参考图中液体自上而下由深到浅的过渡。"""
    m, nt, out = new_mat("PerfumeAmber")
    g = nt.nodes.new("ShaderNodeBsdfGlass")
    g.inputs["Roughness"].default_value = 0.0
    g.inputs["IOR"].default_value = 1.36
    nt.links.new(g.outputs[0], out.inputs["Surface"])
    v = nt.nodes.new("ShaderNodeVolumeAbsorption")
    v.inputs["Color"].default_value = (*LIQ_VOL_COLOR, 1)
    nt.links.new(v.outputs[0], out.inputs["Volume"])

    # 沿瓶身局部 Z 的渐变系数 t：0=液面(顶) 1=腔底(底)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = (Z_CB + GAP) * MM
    mr.inputs["From Max"].default_value = Z_LIQ * MM
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])

    # 表面色：顶 → 底
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = 'RGBA'
    mixc.inputs["A"].default_value = (*LIQ_SURF_TOP, 1)
    mixc.inputs["B"].default_value = (*LIQ_SURF_BOT, 1)
    nt.links.new(mr.outputs[0], mixc.inputs["Factor"])
    nt.links.new(mixc.outputs["Result"], g.inputs["Color"])

    # 吸收密度：顶 → 底
    mixd = nt.nodes.new("ShaderNodeMapRange")
    mixd.inputs["From Min"].default_value = 0.0
    mixd.inputs["From Max"].default_value = 1.0
    mixd.inputs["To Min"].default_value = LIQ_DENS_TOP
    mixd.inputs["To Max"].default_value = LIQ_DENS_BOT
    nt.links.new(mr.outputs[0], mixd.inputs["Value"])
    nt.links.new(mixd.outputs[0], v.inputs["Density"])
    return m


def mat_metal(name, color, rough, emit=None):
    m, nt, out = new_mat(name)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*emit[0], 1)
        p.inputs["Emission Strength"].default_value = emit[1]
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def mat_emit(name, color, strength, grad=None, ramp=None, axis="Y"):
    """grad=(v0, v1): 沿物体局部 axis 方向(Generated 0→1)的线性强度渐变
    ramp=[(pos, value), ...]: 沿局部 axis 的多段渐变"""
    m, nt, out = new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    if ramp:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        cr = nt.nodes.new("ShaderNodeValToRGB")
        el = cr.color_ramp.elements
        el[0].position = ramp[0][0]
        el[0].color = (ramp[0][1],) * 3 + (1,)
        el[1].position = ramp[-1][0]
        el[1].color = (ramp[-1][1],) * 3 + (1,)
        for pos, val in ramp[1:-1]:
            e2 = el.new(pos)
            e2.color = (val,) * 3 + (1,)
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs[axis], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], e.inputs["Strength"])
    elif grad:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = grad[0]
        mr.inputs["To Max"].default_value = grad[1]
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs[axis], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], e.inputs["Strength"])
    else:
        e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ 建模
def build_recess_cutter():
    hw, z0, z1, r = 28.5, 13.5, 67.5, 8.0
    sec = rounded_rect_section(hw, (z1 - z0) / 2.0, r, 12, 1.0)
    sec = list(reversed(sec))
    zc = (z0 + z1) / 2.0
    ring_a = [(x, -32.0, zc + y) for (x, y) in sec]
    ring_b = [(x, -18.4, zc + y) for (x, y) in sec]
    v, f = loft([ring_a, ring_b], True, True)
    return make_obj("RecessCutter", v, f, None, 30.0)


def tube_mesh(path, radius, nseg):
    verts, faces = [], []
    tans = []
    for i, p in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(len(path) - 1, i + 1)]
        tans.append((b - a).normalized())
    u = Vector((1, 0, 0))
    u = (u - tans[0] * u.dot(tans[0])).normalized()
    for i, p in enumerate(path):
        t = tans[i]
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        for j in range(nseg):
            a = 2 * math.pi * j / nseg
            verts.append(tuple(p + (u * math.cos(a) + w * math.sin(a)) * radius))
    n = len(path)
    for i in range(n - 1):
        for j in range(nseg):
            j2 = (j + 1) % nseg
            faces.append((i * nseg + j, i * nseg + j2, (i + 1) * nseg + j2, (i + 1) * nseg + j))
    faces.append(tuple(reversed(range(nseg))))
    faces.append(tuple(range((n - 1) * nseg, n * nseg)))
    return verts, faces


def build_bottle(tag, mats, parent):
    objs = []
    zs = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.6, 4.5, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26,
          29, 32, 35, 38, 41, 44, 47, 50, 53, 56, 59, Z_SH]
    for i in range(1, 25):
        zs.append(Z_SH + B_SH * math.sin(math.radians(90.0 * i / 24)))
    rings = [[(x, y, z) for (x, y) in body_section(z)] for z in zs]
    v, f = loft(rings, True, True)
    body = make_obj("GlassBody_" + tag, v, f, mats["glass"], 22.0)
    objs.append(body)

    if USE_RECESS:
        cutter = build_recess_cutter()
        mod = body.modifiers.new("recess", 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = cutter
        mod.solver = 'EXACT'
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        new_me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
        body.modifiers.clear()
        old = body.data
        body.data = new_me
        bpy.data.meshes.remove(old)
        new_me.shade_smooth()
        new_me.set_sharp_from_angle(angle=math.radians(22.0))
        bpy.data.objects.remove(cutter, do_unlink=True)

    cz = []
    for i in range(1, 15):
        cz.append(Z_CB + H_C * (1 - math.cos(math.radians(90.0 * i / 14))))
    z0, z1 = Z_CB + H_C, Z_CT - FT
    for i in range(1, 13):
        cz.append(z0 + (z1 - z0) * i / 12)
    for i in range(1, 9):
        cz.append(Z_CT - FT + FT * math.sin(math.radians(90.0 * i / 8)))
    rings = [[(x, y, z) for (x, y) in cavity_section(z)] for z in cz]
    v, f = loft(rings, True, True, flip=True)
    objs.append(make_obj("Cavity_" + tag, v, f, mats["glass"], 30.0))

    lz = []
    for i in range(1, 15):
        lz.append(Z_CB + GAP + H_C * (1 - math.cos(math.radians(90.0 * i / 14))))
    z0 = Z_CB + GAP + H_C
    for i in range(1, 13):
        lz.append(z0 + (Z_LIQ - z0) * i / 12)
    rings = [[(x, y, z) for (x, y) in cavity_section(z, GAP)] for z in lz]
    v, f = loft(rings, True, True)
    objs.append(make_obj("Liquid_" + tag, v, f, mats["liquid"], 30.0))

    P0, P1, P2 = Vector((0, 0, 73.0)), Vector((0, 0, 50.0)), Vector((-13.5, -4.5, 19.8))
    path = []
    for i in range(41):
        t = i / 40
        path.append((1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2)
    v, f = tube_mesh(path, 0.55, 12)
    objs.append(make_obj("DipTube_" + tag, v, f, mats["gold"], 40.0))

    prof = [(0.0, Z_COL0), (COLLAR_R - 0.4, Z_COL0), (COLLAR_R, Z_COL0 + 0.4),
            (COLLAR_R, Z_COL1 - 0.4), (COLLAR_R - 0.4, Z_COL1), (0.0, Z_COL1)]
    v, f = revolve(prof, 96)
    objs.append(make_obj("Collar_" + tag, v, f, mats["silver2"], 25.0))

    def oct_ring(hw, z):
        R = hw / math.cos(math.radians(22.5))
        return [(R * math.cos(math.radians(22.5 + 45 * k)), R * math.sin(math.radians(22.5 + 45 * k)), z)
                for k in range(8)]
    rings = [oct_ring(hw, z) for (z, hw) in CAP_PROFILE]
    v, f = loft(rings, True, True)
    objs.append(make_obj("Cap_" + tag, v, f, mats["silver"], 20.0))

    for o in objs:
        o.parent = parent
    return objs


def mat_softbox(name, strength, color=(1, 1, 1), edge=(0.30, 0.30)):
    """柔边柔光箱：四边 smoothstep 衰减到 0。
    硬边灯板在镜面金属上会反射成一块块死板的色块，柔边才能得到参考图那种
    棱面内连续过渡的金属明暗。"""
    m, nt, out = new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])

    def falloff(axis, ew):
        a = nt.nodes.new("ShaderNodeMapRange")
        a.interpolation_type = 'SMOOTHSTEP'
        a.inputs["From Min"].default_value = 0.0
        a.inputs["From Max"].default_value = ew
        a.inputs["To Min"].default_value = 0.0
        a.inputs["To Max"].default_value = 1.0
        b = nt.nodes.new("ShaderNodeMapRange")
        b.interpolation_type = 'SMOOTHSTEP'
        b.inputs["From Min"].default_value = 1.0 - ew
        b.inputs["From Max"].default_value = 1.0
        b.inputs["To Min"].default_value = 1.0
        b.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs[axis], a.inputs["Value"])
        nt.links.new(sep.outputs[axis], b.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = 'MULTIPLY'
        nt.links.new(a.outputs[0], mul.inputs[0])
        nt.links.new(b.outputs[0], mul.inputs[1])
        return mul

    fx = falloff("X", edge[0])
    fy = falloff("Y", edge[1])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(fx.outputs[0], m1.inputs[0])
    nt.links.new(fy.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs[0], m2.inputs[0])
    m2.inputs[1].default_value = strength
    nt.links.new(m2.outputs[0], e.inputs["Strength"])
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def add_plane(name, loc, rot, sx, sy, mat):
    me = bpy.data.meshes.new(name)
    hx, hy = sx / 2, sy / 2
    me.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.visible_camera = False
    ob.visible_shadow = False
    me.materials.append(mat)
    return ob


def add_az_plane(name, phi_deg, r, z, w, h, mat):
    """竖直灯板，位于方位角 phi（自相机方向 -Y 起算，+X 为正）、半径 r 处，正对原点。
    方位角决定它出现在圆柱形金属件（瓶颈环）的哪个位置：
    环上某点法线与相机夹角 θ 时，反射方向方位角 = 2θ。"""
    phi = math.radians(phi_deg)
    return add_plane(name, (r * math.sin(phi), -r * math.cos(phi), z),
                     (math.radians(90), 0, phi), w, h, mat)


def build_studio():
    """暗场布光：背景亮幕给玻璃透射，四周黑场给玻璃/金属勾边，柔边柔光箱给高光。
    灯位按参考图反推：瓶颈环亮带出现在方位角约 -54° 与 +80°，正前方与两侧后方压暗。"""
    w = bpy.data.worlds.new("Studio")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (0.848, 0.846, 0.852, 1)
    bg_env = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = (0.04, 0.04, 0.045, 1)
    el[1].position = 1.0
    el[1].color = (0.30, 0.30, 0.32, 1)
    e = el.new(0.5)
    e.color = (0.05, 0.05, 0.055, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg_env.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_env.outputs[0], mix.inputs[1])
    nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])

    R = math.radians
    black = mat_emit("M_Black", (0, 0, 0), 0.0)
    S = {}
    # 背景亮幕：玻璃透射看到的亮背景
    S["backdrop"] = add_plane("Backdrop", (0, 0.55, 0.05), (R(90), 0, 0), 2.2, 1.5,
                              mat_emit("M_Backdrop", (1, 1, 1), 1.0, grad=(0.74, 0.86)))
    # 相机后方：地平线处压到近黑（瓶颈环正中反射这里），下方渐亮
    S["front"] = add_plane("FrontBox", (0, -0.55, 0.08), (R(-90), 0, 0), 0.56, 1.3,
                           mat_emit("M_Front", (1, 1, 1), 1.0,
                                    ramp=[(0.0, 0.004), (0.50, 0.012), (0.72, 0.40), (1.0, 0.95)]))
    # 顶部柔光箱（瓶盖顶部倒角反射这里）
    S["top"] = add_plane("TopBox", (0, 0.0, 0.45), (R(180), 0, 0), 1.2, 0.8, mat_emit("M_Top", (1, 1, 1), 0.85))
    # 地面柔光：瓶盖外翻棱面（法线朝下）反射这里。
    # 左棱面反射 x≈-0.56、正棱面反射 x≈0、右棱面反射 x≈+0.56 → 左暗、正中更暗、右侧最亮
    S["floor"] = add_plane("FloorBox", (0, 0.0, -0.30), (0, 0, 0), 1.8, 1.4,
                           mat_emit("M_Floor", (1, 1, 1), 1.0, axis="X",
                                    ramp=[(0.0, 0.26), (0.19, 0.32), (0.5, 0.14), (0.81, 0.60), (1.0, 0.48)]))
    # 左主光 / 右辅光：柔边柔光箱，方位角按参考图瓶颈环亮带位置反推
    S["keyL"] = add_az_plane("KeyL", -54, 0.45, 0.10, 0.26, 0.42,
                             mat_softbox("M_KeyL", 1.05, edge=(0.35, 0.30)))
    S["fillR"] = add_az_plane("FillR", 80, 0.45, 0.10, 0.26, 0.42,
                              mat_softbox("M_FillR", 0.95, edge=(0.35, 0.30)))
    # 左右窄条灯：玻璃圆角处的高光线
    S["stripL"] = add_az_plane("StripL", -108, 0.30, -0.020, 0.09, 0.16,
                               mat_softbox("M_StripL", 1.6, edge=(0.50, 0.15)))
    S["stripR"] = add_az_plane("StripR", 108, 0.30, -0.020, 0.09, 0.16,
                               mat_softbox("M_StripR", 1.3, edge=(0.50, 0.15)))
    # 两侧后方黑旗：给玻璃/金属勾暗边
    S["flagL"] = add_az_plane("FlagL", -128, 0.62, 0.05, 0.9, 0.45, black)
    S["flagR"] = add_az_plane("FlagR", 128, 0.62, 0.05, 0.9, 0.45, black)
    # 俯视图专用：相机后方的斜向柔光箱（照亮瓶盖顶面，强度按参考图俯视瓶盖灰度反推）
    S["topview"] = add_plane("TopViewBox", (-0.10, -0.50, 0.22), (R(-90), 0, R(-18)), 0.9, 0.6,
                             mat_emit("M_TopView", (1, 1, 1), 1.0, grad=(0.14, 0.56)))
    return S


def add_label(text, x_mm, z_mm, font, mat, size=4.6):
    cu = bpy.data.curves.new("Label", 'FONT')
    cu.body = text
    if font:
        cu.font = font
    cu.size = size * MM
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new("Label_" + text[:3], cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x_mm * MM, -0.30, z_mm * MM)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.visible_shadow = False
    cu.materials.append(mat)
    return ob


def load_pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    return px


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    mats = {
        "glass": mat_glass(),
        "liquid": mat_liquid(),
        # 参考图金属并非中性银：R/B≈1.05，带一点暖调；镜面粗糙度略放宽以得到柔和的明暗过渡
        "silver": mat_metal("SilverPolished", (0.972, 0.928, 0.868), 0.17),
        "silver2": mat_metal("SilverMirror", (0.975, 0.932, 0.872), 0.07),
        "gold": mat_metal("GoldTube", (0.98, 0.80, 0.50), 0.22, emit=((1.0, 0.98, 0.92), 1.0)),
    }
    studio = build_studio()

    root = bpy.data.objects.new("BottleRoot", None)
    scene.collection.objects.link(root)
    build_bottle("main", mats, root)

    # ---- 金属专用补光：只照金属件（灯光链接），用来复现参考图瓶颈环上
    #      「亮带两侧还有一段中灰过渡」的明暗层次，而不影响玻璃的暗边
    recv = bpy.data.collections.new("MetalReceivers")
    for o in scene.objects:
        if o.name.startswith(("Cap_", "Collar_")):
            recv.objects.link(o)
    # (方位角, 强度)：按参考图瓶颈环各采样点反推的反射亮度
    for name, phi, w, st in (("ShL1", -84, 0.32, 0.36), ("ShL2", -28, 0.22, 0.27),
                             ("ShL3", -126, 0.30, 0.045), ("ShR1", 50, 0.24, 0.26),
                             ("ShR2", 118, 0.30, 0.052)):
        ob = add_az_plane(name, phi, 0.45, 0.10, w, 0.42,
                          mat_softbox("M_" + name, st, edge=(0.40, 0.30)))
        ob.light_linking.receiver_collection = recv
        studio[name] = ob

    font = None
    for fp in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\Deng.ttf"):
        if os.path.exists(fp):
            try:
                font = bpy.data.fonts.load(fp)
                break
            except Exception as e:
                print("font fail", fp, e)
    lmat = mat_emit("M_Label", (0.16, 0.16, 0.18), 1.0)
    zl = Z_FRAME_C - FRAME_H / 2.0 + 14.8
    labels = [add_label("正视图 FRONT", -VIEW_DX, zl, font, lmat),
              add_label("侧视图 SIDE", 0.0, zl, font, lmat),
              add_label("俯视图 TOP", VIEW_DX, zl, font, lmat)]

    cam_d = bpy.data.cameras.new("OrthoCam")
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = FRAME_W * MM
    cam_d.clip_start = 0.05
    cam_d.clip_end = 10.0
    cam = bpy.data.objects.new("OrthoCam", cam_d)
    scene.collection.objects.link(cam)
    cam.location = (0, -1.0, Z_FRAME_C * MM)
    cam.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = cam

    scene.render.engine = 'CYCLES'
    c = scene.cycles
    c.device = 'CPU'
    c.samples = SAMPLES
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.008
    c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    c.max_bounces = 32
    c.transmission_bounces = 28
    c.glossy_bounces = 16
    c.diffuse_bounces = 4
    c.volume_bounces = 2
    c.transparent_max_bounces = 16
    c.blur_glossy = 0.6
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'

    # ---- 交付视图整理：归类集合 + 视口隐藏灯具 + 打开即相机视角/材质预览
    def ensure_col(name):
        c = bpy.data.collections.get(name)
        if c is None:
            c = bpy.data.collections.new(name)
            scene.collection.children.link(c)
        return c

    col_prod = ensure_col("01_Product_Bottle")
    col_rig = ensure_col("02_Studio_Rig")
    col_anno = ensure_col("03_Annotations")
    col_cam = ensure_col("04_Cameras")
    for ob in list(scene.objects):
        n = ob.name
        if n == "OrthoCam":
            target = col_cam
        elif n.startswith("Label_"):
            target = col_anno
        elif n == "BottleRoot" or n.endswith("_main"):
            target = col_prod
        else:
            target = col_rig
        for c in list(ob.users_collection):
            if c.name == "MetalReceivers":      # 灯光链接的接收者集合不能动，否则金属补光失效
                continue
            c.objects.unlink(ob)
        target.objects.link(ob)
    # 视口用 Rendered(Cycles)，灯光必须进入视口依赖图，否则渲染视口缺光、液体发暗。
    # 灯板 visible_camera=False，不会挡住相机画面；只隐藏俯视专用灯（正视不亮）。
    col_rig.hide_viewport = False
    for _o in col_rig.objects:
        _o.hide_set(False)
    studio["topview"].hide_set(True)
    # ---- 视口显示色备用（若用户按 Z 切到 SOLID 时代表成品外观）。
    #      diffuse_color 为线性值，由成品图实测 sRGB 转换而来。
    def _srgb2lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    _viewport_colors = {
        "PerfumeAmber": (0.761, 0.522, 0.321),
        "CrystalGlass": (0.900, 0.905, 0.915),
        "SilverPolished": (0.560, 0.540, 0.520),
        "SilverMirror": (0.560, 0.540, 0.520),
        "GoldTube": (0.990, 0.780, 0.610),
        "M_Label": (0.160, 0.160, 0.180),
    }
    for _m in bpy.data.materials:
        if _m.name in _viewport_colors:
            _m.diffuse_color = (*[_srgb2lin(c) for c in _viewport_colors[_m.name]], 1.0)
    for lab in labels:
        lab.hide_set(True)
        lab.hide_render = True
    labels[0].location.x = 0.0
    labels[0].hide_set(False)
    labels[0].hide_render = False
    studio["topview"].hide_render = True
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type == 'VIEW_3D':
                sp = area.spaces.active
                sp.region_3d.view_perspective = 'CAMERA'
                # 视口用 RENDERED(Cycles)：液体橙色与透明玻璃和成品渲染完全一致。
                # 影棚灯需 hide_viewport=False 且对象 hide_set(False) 才会进入
                # 视口依赖图；灯板 visible_camera=False 不会入镜遮挡瓶体。
                # 注意：后台 open_mainfile 会把 RENDERED 降级为 SOLID，这只是
                # 无界面模式的假象；GUI 打开会保留文件中保存的 RENDERED。
                sp.shading.type = 'RENDERED'
                sp.overlay.show_floor = False
                sp.overlay.show_axis_x = False
                sp.overlay.show_axis_y = False
                sp.overlay.show_cursor = False
                sp.overlay.show_relationship_lines = False
    scene.cycles.preview_samples = 16   # 核显实时预览降档，避免 Rendered 视口卡顿
    try:
        scene.cycles.use_preview_denoising = True
    except Exception:
        pass
    bpy.ops.object.select_all(action='DESELECT')

    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + ".blend")

    # 三个视图：瓶体始终在原点，仅旋转瓶体 + 平移相机，布光完全一致
    views = [("front", (0, 0, 0), -VIEW_DX),
             ("side", (0, 0, math.radians(-90)), 0.0),
             ("top", (math.radians(90), 0, 0), VIEW_DX)]
    base = os.path.splitext(OUT)[0]
    paths = []
    for i, (tag, rot, cam_x) in enumerate(views):
        root.rotation_euler = rot
        if tag == "top":
            root.location = (0, 51.0 * MM, 51.0 * MM)
        else:
            root.location = (0, 0, 0)
        cam.location.x = cam_x * MM
        labels[i].location.x = 0.0
        for j, lab in enumerate(labels):
            lab.hide_render = (j != i)
        studio["topview"].hide_render = (tag != "top")
        p = f"{base}_{tag}.png"
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
        print("VIEW_DONE", tag, p)

    # ---- 拼版
    W, H = RES_X, RES_Y
    px_per_mm = W / FRAME_W
    c1 = int(round(W / 2 - CUT_MM * px_per_mm))
    c2 = int(round(W / 2 + CUT_MM * px_per_mm))
    off = int(round(0.6 * W))
    front, side, top = (load_pixels(p) for p in paths)
    canvas = np.zeros((H, W, 4), dtype=np.float32)
    canvas[:, :, 3] = 1.0
    canvas[:, :c1] = front[:, off:off + c1]
    canvas[:, c1:c2] = side[:, c1:c2]
    canvas[:, c2:] = top[:, c2 - off:c2 - off + (W - c2)]
    img = bpy.data.images.new("Composite", W, H, alpha=False)
    img.pixels = canvas.ravel().tolist()
    img.filepath_raw = OUT
    img.file_format = 'PNG'
    img.save()
    print("RENDER_DONE", OUT)


main()
