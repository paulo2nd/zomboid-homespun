"""Poster, icone e preview do mod, montados com os proprios modelos do Homespun.

Rodar:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P art/blender/make_branding.py -- <raiz do projeto>

Saida: SO icon.png 128x128 transparente (mod.info: icon=icon.png), em art/branding/ e copiado para Homespun/42/.
Poster, preview e vitrines sao as imagens feitas no Gemini (2026-12-03): este script nao as gera nem as toca.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import make_models as mm

OUT = os.path.join(mm.ROOT, "art/branding")
os.makedirs(OUT, exist_ok=True)
PAL = {item: pal for item, _, pal in mm.ITEMS}


def place(item, mesh_fn, loc, rot=(0, 0, 0), scale=1.0):
    ob = mm.make_obj(item + "_b", mesh_fn())
    img = mm.save_png(os.path.join(OUT, f"_tex_{item}.png"), mm.make_atlas(PAL[item]), mm.TEX)
    mm.set_tex(ob, img)
    ob.location, ob.rotation_euler, ob.scale = loc, rot, (scale,) * 3
    bsdf0 = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
    bsdf0.inputs["Roughness"].default_value = 0.9
    if item.endswith("Lit"):  # brasa acende de verdade
        nt = ob.data.materials[0].node_tree
        bsdf = nt.nodes["Principled BSDF"]
        nt.links.new(nt.nodes["Image Texture"].outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.6
    return ob


def text(body, size, loc, color, extrude=0.01):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x = body, size, extrude, "CENTER"
    ob = bpy.data.objects.new(body, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(CAM_TILT), 0, 0)
    mat = bpy.data.materials.new(body)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Emission Color"].default_value = color
    b.inputs["Emission Strength"].default_value = 0.35
    cu.materials.append(mat)
    return ob


def ground():
    me = bpy.data.meshes.new("ground")
    bm = bmesh.new()
    s = 4.0
    v = [bm.verts.new(c) for c in ((-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.verify()
    for l, c in zip(f.loops, ((0, 0), (3, 0), (3, 3), (0, 3))):
        l[uv].uv = c
    bm.to_mesh(me)
    ob = bpy.data.objects.new("ground", me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    # tabua escura: so o quadrante de veio, repetido
    import numpy as np
    atlas = mm.make_atlas({k: ("noise", (0.16, 0.11, 0.07)) for k in range(4)})
    tex.image = mm.save_png(os.path.join(OUT, "_tex_ground.png"), atlas, mm.TEX)
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(mat)


CAM_TILT = 40
CAM_LOC = (0, -1.55, 1.75)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.015, 0.01, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
    sc.view_settings.view_transform = "Standard"
    ground()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 40
    cam.location = CAM_LOC
    cam.rotation_euler = (math.radians(CAM_TILT), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def light(name, loc, energy, color):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color = energy, color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    bpy.context.scene.collection.objects.link(lo)


def shot(sc, path, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def caption(title, sub, aspect=1.0):
    """Texto preso a camera, no terco de cima do quadro."""
    cam = bpy.context.scene.camera
    bpy.context.view_layer.update()
    d = 1.2  # distancia na frente da camera
    half_w = d * 18 / cam.data.lens  # sensor 36 mm
    half_h = half_w / aspect
    for body, k, dy, col, ext in ((title, 0.22, 0.74, (0.95, 0.82, 0.55, 1), 0.012),
                                  (sub, 0.11, 0.55, (0.88, 0.72, 0.48, 1), 0.004)):
        if not body:
            continue
        # cabe na largura (letra ~0.55 do tamanho) e nao passa da faixa de cima
        size = min(2 * half_w * 0.85 / (0.68 * len(body)), half_h * k * 2)
        ob = text(body, size, (0, 0, 0), col, ext)
        ob.visible_shadow = False
        ob.location = cam.matrix_world @ Vector((0, half_h * dy, -d))
        ob.rotation_euler = cam.rotation_euler


# vitrines da Workshop: (arquivo, titulo, subtitulo, [(item, malha, (x, y), giro em graus, escala)])
SHOWCASES = [
    ("vitrine_fogo.png", "Fogo e luz", "tocha e vela de sebo, gordura animal", [
        ("HS_TallowTorchLit", mm.torch_lit, (-0.55, -0.15), 20, 1.5),
        ("HS_TallowCandleLit", mm.tallow_candle, (0.2, 0.15), 0, 2.2),
        ("HS_TallowCandle", mm.tallow_candle, (0.3, -0.12), 0, 2.2),
        ("HS_Tallow", mm.tallow, (0.55, 0.05), 0, 2.4),
        ("HS_AnimalFat", mm.animal_fat, (0.7, -0.3), 40, 2.4)]),
    ("vitrine_ferramentas.png", "Madeira e ferramentas", "cunhas, prancha rachada, cavilhas, tesoura de osso", [
        ("HS_RoughPlank", mm.rough_plank, (-0.6, 0.1), -10, 0.9),
        ("HS_WoodenWedge", mm.wedge, (0.25, 0.1), 110, 2.2),
        ("HS_WoodenWedge", mm.wedge, (0.45, 0.0), 70, 2.2),
        ("HS_WoodenPeg", mm.peg, (-0.1, -0.35), 15, 3.0),
        ("HS_WoodenPeg", mm.peg, (0.0, -0.42), 50, 3.0),
        ("HS_WoodenPeg", mm.peg, (0.1, -0.3), 95, 3.0),
        ("HS_BoneShears", mm.bone_shears, (0.45, -0.35), 30, 2.6),
        ("HS_LeatherHinge", mm.leather_hinge, (0.85, -0.05), -20, 2.6),
        ("HS_WoodenHandle", mm.wooden_handle, (0.8, 0.35), 10, 2.6)]),
    ("vitrine_cozinha.png", "Barro, couro e água", "panela de barro, cantil, tampa selada, cola de couro", [
        ("HS_ClayPotStew", mm.clay_pot, (-0.45, 0.1), 0, 2.4),
        ("HS_ClayCookingPotUnfired", mm.clay_pot, (0.15, 0.3), 0, 1.8),
        ("HS_LeatherCanteen", mm.leather_canteen, (0.6, 0.05), -25, 2.6),
        ("HS_SealedLid", mm.sealed_lid, (0.05, -0.3), 0, 3.0),
        ("HS_HideGlue", mm.hide_glue, (0.45, -0.38), 0, 3.0)]),  # barbante usa malha vanilla (mm.VANILLA)
]


def showcase(fname, title, sub, layout, w, h):
    sc, cam = setup()
    cam.location = (0, -2.05, 2.15)  # mais afastada: itens inteiros abaixo do titulo
    for item, fn, (x, y), rz, k in layout:
        place(item, fn, (x, y - 0.5, 0), (0, 0, math.radians(rz)), k)
    caption(title, sub, w / h)
    light("key", (-1.0, -1.5, 2.0), 220, (1.0, 0.9, 0.8))
    light("warm", (0.2, -0.75, 0.45), 40, (1.0, 0.6, 0.25))
    shot(sc, os.path.join(OUT, fname), w, h)


def main():
    sc, cam = setup()
    S = 2.2
    place("HS_RoughPlank", mm.rough_plank, (-0.55, -0.08, 0), (0, 0, math.radians(-8)), 0.8)
    place("HS_TallowTorchLit", mm.torch_lit, (-0.3, -0.62, 0.03), (0, 0, math.radians(22)), 1.6)
    place("HS_ClayPotStew", mm.clay_pot, (0.45, -0.05, 0), scale=S)
    place("HS_TallowCandleLit", mm.tallow_candle, (0.02, 0.00, 0), scale=S * 1.3)
    place("HS_WoodenWedge", mm.wedge, (0.32, -0.65, 0), (0, 0, math.radians(120)), S)
    place("HS_WoodenWedge", mm.wedge, (0.55, -0.52, 0), (0, 0, math.radians(75)), S)
    for i in range(3):
        place("HS_WoodenPeg", mm.peg, (0.05 + i * 0.07, -0.38 - i * 0.03, 0), (0, 0, math.radians(20 + i * 35)), S)
    place("HS_LeatherCanteen", mm.leather_canteen, (0.8, -0.30, 0), (0, 0, math.radians(-30)), S)
    caption("HOMESPUN", "Pre-Industrial Survival")
    light("torch", (0.0, -0.45, 0.35), 50, (1.0, 0.55, 0.2))
    light("candle", (0.02, 0.0, 0.5), 15, (1.0, 0.7, 0.35))
    light("fill", (-1.0, -1.5, 2.0), 220, (1.0, 0.9, 0.8))

    # So o icone (Paulo, 2026-12-03): poster, preview e vitrines agora sao as imagens feitas no Gemini e nao
    # podem ser sobrescritas. Para voltar a gerar, recolocar aqui os shot() de poster/preview e o loop de SHOWCASES.
    icon_shot(sc, cam)
    for f in os.listdir(OUT):
        if f.startswith("_"):
            os.remove(os.path.join(OUT, f))
    import shutil
    dst = {"icon.png": "Homespun/42"}
    for f, d in dst.items():
        os.makedirs(os.path.join(mm.ROOT, d), exist_ok=True)
        shutil.copy(os.path.join(OUT, f), os.path.join(mm.ROOT, d, f))
    print("[HS] branding pronto")


def icon_shot(sc, cam):
    # icone: so a tocha acesa sobre fundo transparente, sem texto
    for o in sc.objects:
        if o.type in {"MESH", "FONT"}:
            o.hide_render = not o.name.startswith("HS_TallowTorchLit")
    sc.render.film_transparent = True
    torch = next(o for o in sc.objects if o.name.startswith("HS_TallowTorchLit"))
    c = torch.matrix_world @ Vector((0.2, 0, 0))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.2
    cam.location = c + Vector((0.6, -0.9, 1.2))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    shot(sc, os.path.join(OUT, "_icon_big.png"), 512, 512)
    mm.ICON = 128
    mm.make_icon(os.path.join(OUT, "_icon_big.png"), os.path.join(OUT, "icon.png"))


main()
