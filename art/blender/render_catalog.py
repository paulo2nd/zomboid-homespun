"""Catalogo de conferencia: renderiza TODOS os modelos do mod em PNG, cada um com legenda
(nome do item em portugues, id, triangulos e a descricao do tooltip).

Rodar (background):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P art/blender/render_catalog.py -- <raiz do projeto>

Saida (so leitura do mod, nao grava nada em mod/):
  art/renders/catalogo/<model>.png   800x1000, modelo em cima e legenda embaixo
  art/renders/catalogo/_todos.png    folha com todos, 4 colunas

Malhas, texturas e lista de itens vem do make_models.py (ITEMS, VANILLA, HAND_MODELS),
nomes e descricoes de mod/42/media/lua/shared/Translate/PTBR (ItemName.json e Tooltip.json).
"""
import sys, os, json, math, tempfile, textwrap
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_models as mm  # so importa: o main do make_models fica sob __name__ == "__main__"

OUT = os.path.join(mm.ROOT, "art/renders/catalogo")
os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp(prefix="hs_cat_")  # texturas temporarias, para nao regravar nada em mod/
TR = os.path.join(mm.MEDIA, "lua/shared/Translate/PTBR")
NAMES = json.load(open(os.path.join(TR, "ItemName.json"), encoding="utf-8"))
TIPS = json.load(open(os.path.join(TR, "Tooltip.json"), encoding="utf-8"))
W, H_IMG, H_CAP = 800, 800, 200
SUFFIXES = ("Lit", "Unfired", "_Open", "Head", "_Hand")


def describe(item):
    """(nome, descricao) do item; variantes sem tooltip proprio herdam a do item base."""
    name = NAMES.get(f"Homespun.{item}", item)
    base = item
    while f"Tooltip_{base}" not in TIPS:
        cut = next((s for s in SUFFIXES if base.endswith(s)), None)
        if not cut:
            break
        base = base[: -len(cut)]
    return name, TIPS.get(f"Tooltip_{base}", "")


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.show_cavity = True
sc.world = bpy.data.worlds.new("w")
sc.render.film_transparent = False
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
sc.collection.objects.link(cam)
sc.camera = cam
VIEW = Vector((1.0, -1.1, 1.0)).normalized()

# lista de renders: (nome do model, mesh, textura/paleta, legenda extra)
jobs = [(item, mesh, item, "") for item, mesh, _ in mm.ITEMS]
jobs += [(m, mesh, tex, "versão na mão") for m, mesh, tex, _ in mm.HAND_MODELS]
jobs += [(item, None, item, "malha do jogo") for item in mm.VANILLA]
pal = {item: p for item, _, p in mm.ITEMS}

objs, texs = {}, {}
for model, mesh, tex, _ in jobs:
    if mesh and mesh not in objs:
        objs[mesh] = mm.make_obj(mesh, mm.MESHES[mesh]())
    if tex in pal and tex not in texs:
        texs[tex] = mm.save_png(os.path.join(TMP, tex + ".png"), mm.make_atlas(pal[tex]), mm.TEX)
for item, (_, _, png, _, color) in mm.VANILLA.items():
    objs[item] = mm.import_vanilla(item)
    texs[item] = mm.tint_png(os.path.join(mm.VREF, png + ".png"), os.path.join(TMP, item + ".png"), color)


def shoot_model(ob, path):
    sc.display.shading.color_type = "TEXTURE"
    for o in sc.objects:
        o.hide_render = o is not ob and o.type in {"MESH", "FONT"}
    ob.hide_render = False
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    c = sum(pts, Vector()) / len(pts)
    cam.location = c + VIEW * 5
    cam.rotation_euler = (-VIEW).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    loc = [inv @ p for p in pts]
    cam.data.ortho_scale = 1.15 * max(max(p[k] for p in loc) - min(p[k] for p in loc) for k in (0, 1))
    xs, ys = [p.x for p in loc], [p.y for p in loc]
    cam.location = cam.matrix_world @ Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0))
    sc.render.resolution_x, sc.render.resolution_y = W, H_IMG
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def shoot_caption(lines, path):
    """Legenda: objetos de texto num plano longe do modelo, camera ortogonal de cima."""
    sc.display.shading.color_type = "OBJECT"
    for o in sc.objects:
        o.hide_render = o.type == "MESH"
    texts = []
    y = 0.0
    for txt, size, col in lines:
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = txt
        cu.size = size
        ob = bpy.data.objects.new("t", cu)
        ob.location = (100.0 - 3.8, 100.0 + 0.85 - y - size, 0)
        ob.color = (*col, 1)
        sc.collection.objects.link(ob)
        texts.append(ob)
        y += size * 1.3
    cam.location = (100.0, 100.0, 10.0)
    cam.rotation_euler = (0, 0, 0)
    cam.data.ortho_scale = 8.0  # 8 x 2 unidades = 800 x 200 px
    sc.render.resolution_x, sc.render.resolution_y = W, H_CAP
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for ob in texts:
        bpy.data.objects.remove(ob)


def load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.array(im.pixels[:]).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return px


def save(px, path):
    h, w = px.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.pixels = px.ravel().tolist()
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


cards = []
for model, mesh, tex, extra in jobs:
    ob = objs[mesh or model]
    mm.set_tex(ob, texs[tex])
    base_item = tex if mesh else model
    name, tip = describe(base_item)
    title = name + (f" ({extra})" if extra else "")
    lines = [(title, 0.34, (1.0, 0.85, 0.55)),
             (f"{model}   ·   {mm.tris(ob)} triângulos", 0.2, (0.7, 0.7, 0.7))]
    lines += [(ln, 0.2, (0.92, 0.92, 0.92)) for ln in textwrap.wrap(tip, 78)[:3]]
    a, b = os.path.join(TMP, "_m.png"), os.path.join(TMP, "_c.png")
    shoot_model(ob, a)
    shoot_caption(lines, b)
    card = np.concatenate([load(b), load(a)], 0)  # pixels de baixo para cima: legenda fica embaixo
    save(card, os.path.join(OUT, model + ".png"))
    cards.append(card)
    print(f"[HS] catalogo: {model}")

# folha com todos, 4 colunas, cartoes reduzidos para 300 x 375
cols, s = 4, 375 / (H_IMG + H_CAP)
cw, ch = int(W * s), int((H_IMG + H_CAP) * s)
rows = math.ceil(len(cards) / cols)
sheet = np.zeros((rows * ch, cols * cw, 4))
sheet[..., 3] = 1
iy, ix = (np.arange(ch) / s).astype(int), (np.arange(cw) / s).astype(int)
for i, card in enumerate(cards):
    r, c = rows - 1 - i // cols, i % cols
    sheet[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = card[iy][:, ix]
save(sheet, os.path.join(OUT, "_todos.png"))
print(f"[HS] catalogo pronto: {len(cards)} modelos em {OUT}")
