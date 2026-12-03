"""Sprites de construcao do Homespun: porta primitiva e coletor de chuva de couro.

Rodar:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P art/blender/make_tiles.py -- <raiz do projeto>

Saida:
  art/tiles/homespun_01/homespun_01.png + .toml   entrada do pz-pack (pagina com 5 tiles)
  Homespun/42/media/texturepacks/homespun.pack     (via tools/pz-pack)
  Homespun/42/media/homespun.tiles                 definicao (formato tdef v1 do TileZed)
  Homespun/42/media/textures/Item_HS_RainCollectorLeather.png
  art/renders/tiles_*.png                          conferencia

Tiles (nome do sprite = homespun_01_<n>):
  0 porta W fechada, 1 porta N fechada, 2 porta W aberta, 3 porta N aberta, 4-7 coletor S, E, N, W
"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import make_models as mm  # helpers de malha, textura e icone

ROOT = mm.ROOT
SHEET = "homespun_01"
TILEDEF_NAME = "homespun"
TILESET_ID = 1  # id interno do tileset no arquivo (mods usam 1). O numero do mod.info (tiledef=homespun 7311) e outro.
TW, TH = 128, 256  # tile 2x (B41); ponytail: confirmar no B42
OUT_ART = os.path.join(ROOT, "art/tiles", SHEET)
os.makedirs(OUT_ART, exist_ok=True)
os.makedirs(os.path.join(mm.MEDIA, "texturepacks"), exist_ok=True)

# Propriedades copiadas de vanilla-ref/tiles/newtiledefinitions.tiles:
# porta = carpentry_01_48-51 (porta de entity WoodenDoorLvl1; walls_logs e porta de mapa e some ao abrir),
# coletor = carpentry_02_121 (Material2 PlasticBag -> Leather).
_DOOR = [("CanScrap", ""), ("Material", "Door"), ("Material2", "Wood"), ("Material3", "Nails"), ("MaterialType", "Wood")]
# Porta primitiva passou a usar os sprites vanilla (2026-12-02): tiles 0-3 ficam vazios e fora do pack,
# mas o coletor continua nos indices 4-7 para nao mudar os nomes. O desenho da porta segue aqui por referencia.
USED = range(4, 8)
PROPS = [{}, {}, {}, {}]
_COLL = {"BlocksPlacement": "", "CanScrap": "", "CustomName": "Rain Collector", "GroupName": "Leather",
         "IsMoveAble": "", "IsWaterCollector": "", "Material": "Wood", "Material2": "Leather",
         "PickUpWeight": "75", "solidtrans": ""}
# coletor S, E, N, W (tiles 4-7); Facing como a Amphora (crafted_04_32-35) para o jogo girar
PROPS += [dict(_COLL, Facing=f) for f in "SENW"]


# ---------- modelos (1 tile = 1 m; x = leste, y = norte, z = cima) ----------
def door(axis, opened):
    """Porta de tabuas amarradas na borda W (x=0) ou N (y=1) do tile.
    Medidas calibradas pela carpentry_01_48-51 (vanilla-ref/pack_unpacked/Tiles2x15): o vanilla ocupa
    ~51 x 179 px do quadro 128x256, com folga nas pontas -> 0,74 x 1,95 m, centrada na borda."""
    bm, lay = mm.new_bm()
    y0, y1, H = 0.13, 0.87, 1.95
    w = (y1 - y0) / 4
    for i in range(4):  # 4 tabuas verticais com folga
        mm.box(bm, lay, (0, y0 + w * (i + 0.5), H / 2), (0.04, w - 0.01, H), 1, 2)
    for z in (0.35, 1.6):  # travessas
        mm.box(bm, lay, (0.03, 0.5, z), (0.025, y1 - y0 - 0.04, 0.11), 1, 2)
    mm.box(bm, lay, (0.05, y0 + 0.08, 0.95), (0.035, 0.03, 0.15), 1, 2)  # puxador (lado sul)
    for z in (0.35, 1.6):  # dobradicas de couro no lado norte
        mm.box(bm, lay, (0.0, y1 - 0.02, z), (0.06, 0.05, 0.09), 3, 3)
    rot = lambda deg, c: bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(c[0], c[1], 0),
                                          matrix=Matrix.Rotation(math.radians(deg), 3, "Z"))
    # mesmo arranjo do vanilla: W aberta encosta na borda norte, N aberta na borda oeste
    if axis == "W" and opened:
        rot(90, (0, y1))            # gira para dentro em torno da dobradica (ponta norte)
    if axis == "N":
        rot(-90, (0.5, 0.5))        # leva a porta W para a borda norte, centrada
        if opened:
            rot(-90, (y0, 1))       # dobradica na ponta oeste, gira para dentro
    return mm.finish(bm)


def collector(turn=0):
    """Caixote de tabuas 0,8 x 0,8 x 0,7 m com couro esticado e afundado no topo."""
    bm, lay = mm.new_bm()
    c, s, h = 0.5, 0.8, 0.7
    for k in range(3):  # paredes de tabuas (tiras horizontais)
        z = 0.12 + k * 0.23
        mm.box(bm, lay, (c, c - s / 2, z), (s, 0.04, 0.2), 1, 2)
        mm.box(bm, lay, (c, c + s / 2, z), (s, 0.04, 0.2), 1, 2)
        mm.box(bm, lay, (c - s / 2, c, z), (0.04, s, 0.2), 1, 2)
        mm.box(bm, lay, (c + s / 2, c, z), (0.04, s, 0.2), 1, 2)
    # couro: grade 3x3 com o meio afundado
    g = [[bm.verts.new((c - s / 2 + s * i / 2, c - s / 2 + s * j / 2, h + (0 if (i, j) != (1, 1) else -0.12)))
          for j in range(3)] for i in range(3)]
    for i in range(2):
        for j in range(2):
            mm.face(bm, lay, (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]), 3)
    # bica de madeira na frente (lado sul) para a rotacao aparecer
    mm.box(bm, lay, (c, c - s / 2 - 0.08, 0.55), (0.08, 0.16, 0.06), 1, 2)
    # turn = quartos de volta anti-horario: 0 S, 1 E, 2 N, 3 W
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(c, c, 0),
                     matrix=Matrix.Rotation(math.radians(90 * turn), 3, "Z"))
    return mm.finish(bm)


PAL_DOOR = {0: mm.BARK, 1: mm.WOOD, 2: mm.END, 3: mm.LEATHER}
PAL_COLL = {0: mm.BARK, 1: mm.WOOD, 2: mm.END, 3: ("noise", (0.45, 0.28, 0.16))}


# ---------- render isometrico ----------
def iso_camera(sc):
    cam = bpy.data.objects.new("iso", bpy.data.cameras.new("iso"))
    cam.data.type = "ORTHO"
    # projecao 2:1 do PZ: elevacao 30 graus, olhando de SE para NW
    cam.rotation_euler = (math.radians(60), 0, math.radians(45))
    # 1 m na diagonal do piso = TW px  ->  altura da imagem em metros
    cam.data.ortho_scale = math.sqrt(2) * TH / TW
    sc.collection.objects.link(cam)
    sc.camera = cam
    bpy.context.view_layer.update()
    # centro do losango do piso em (0.5, 0.5, 0); fica a TW/4 px do fundo da imagem
    d = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
    px = cam.data.ortho_scale / TH  # metros por pixel
    center_from_bottom = TW / 4
    cam.location = Vector((0.5, 0.5, 0)) - d * 10 + up * ((TH / 2 - center_from_bottom) * px)
    return cam


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "TEXTURE"
    sc.display.shading.show_cavity = True
    sc.world = bpy.data.worlds.new("w")
    sc.render.film_transparent = True

    tex_door = mm.save_png(os.path.join(OUT_ART, "_tex_door.png"), mm.make_atlas(PAL_DOOR), mm.TEX)
    tex_coll = mm.save_png(os.path.join(OUT_ART, "_tex_coll.png"), mm.make_atlas(PAL_COLL), mm.TEX)
    objs = []
    for name, bm, tex in [("door_W", door("W", False), tex_door), ("door_N", door("N", False), tex_door),
                          ("door_W_open", door("W", True), tex_door), ("door_N_open", door("N", True), tex_door),
                          ("coll_S", collector(0), tex_coll), ("coll_E", collector(1), tex_coll),
                          ("coll_N", collector(2), tex_coll), ("coll_W", collector(3), tex_coll)]:
        ob = mm.make_obj(name, bm)
        mm.set_tex(ob, tex)
        objs.append(ob)
        print(f"[HS] {name}: {mm.tris(ob)} triangulos")

    # tiles
    cam = iso_camera(sc)
    sc.render.resolution_x, sc.render.resolution_y = TW, TH
    page = np.zeros((TH, TW * 8, 4))
    for i, ob in enumerate(objs):
        for o in objs:
            o.hide_render = o is not ob
        path = os.path.join(OUT_ART, f"_tile_{i}.png")
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:]).reshape(TH, TW, 4)
        if i in USED:
            page[:, i * TW:(i + 1) * TW] = px
        bpy.data.images.remove(img)
        os.remove(path)
    pimg = bpy.data.images.new(SHEET, TW * 8, TH, alpha=True)
    pimg.pixels = page.ravel().tolist()
    pimg.filepath_raw = os.path.join(OUT_ART, SHEET + ".png")
    pimg.file_format = "PNG"
    pimg.save()
    # preview: pagina sobre fundo cinza, com losango do piso desenhado
    prev = page.copy()
    bg = np.array((0.3, 0.3, 0.3, 1.0))
    prev = prev * prev[..., 3:4] + bg * (1 - prev[..., 3:4])
    yy, xx = np.mgrid[0:TH, 0:TW * 8]
    lx, ly = (xx % TW) - TW / 2, yy - TW / 4  # linha y=0 do numpy e o fundo da imagem no Blender
    diamond = np.abs(np.abs(lx) / (TW / 2) + np.abs(ly) / (TW / 4) - 1) < 0.03
    prev[diamond] = (0.9, 0.9, 0.2, 1)
    pv = bpy.data.images.new("prev", TW * 8, TH, alpha=True)
    pv.pixels = prev.ravel().tolist()
    pv.filepath_raw = os.path.join(ROOT, "art/renders/tiles_homespun_01.png")
    pv.file_format = "PNG"
    pv.save()

    # entrada do pz-pack: pack.toml + <pagina>/page.toml + <pagina>/page.png
    # (Blender guarda a linha 0 embaixo, o PNG salvo tem a linha 0 em cima: pos y = 0)
    src = os.path.join(ROOT, "art/tiles/pack_src")
    os.makedirs(os.path.join(src, SHEET), exist_ok=True)
    with open(os.path.join(src, "pack.toml"), "w") as fh:
        fh.write('version = "V1"\n')
    with open(os.path.join(src, SHEET, "page.toml"), "w") as fh:
        fh.write(f'name = "{SHEET}"\n\n')
        for i in USED:
            fh.write(f"[entries.{SHEET}_{i}]\npos = [{i * TW}, 0]\nsize = [{TW}, {TH}]\n\n")
    with open(os.path.join(OUT_ART, SHEET + ".png"), "rb") as a, open(os.path.join(src, SHEET, "page.png"), "wb") as b:
        b.write(a.read())

    # .tiles (tdef v1, little endian, strings terminadas em \n) — formato de TileZed tiledeffile.cpp
    import struct
    def s(x):
        return x.encode("latin-1") + b"\n"
    out = b"tdef" + struct.pack("<i", 1) + struct.pack("<i", 1)
    out += s(SHEET) + s(SHEET + ".png") + struct.pack("<iii", 8, 1, TILESET_ID)
    out += struct.pack("<i", 8)
    for i in range(8):
        props = PROPS[i] if i < len(PROPS) else {}
        out += struct.pack("<i", len(props))
        for k, v in props.items():
            out += s(k) + s(v)
    with open(os.path.join(mm.MEDIA, TILEDEF_NAME + ".tiles"), "wb") as fh:
        fh.write(out)

    # .pack via pz-pack-tool (compilado em tools/)
    tool = os.path.join(ROOT, "tools/pz-pack/target/release/pz-pack-tool")
    subprocess.run([tool, "pack", src, os.path.join(mm.MEDIA, "texturepacks", TILEDEF_NAME + ".pack")], check=True)
    # confere: desempacota de volta e compara nomes
    chk = os.path.join(ROOT, "art/tiles/_check")
    subprocess.run([tool, "unpack", os.path.join(mm.MEDIA, "texturepacks", TILEDEF_NAME + ".pack"), chk], check=True)
    print("[HS] pack ok:", sorted(os.listdir(chk)))

    # icones de menu (vista 3/4 como os itens)
    for o in objs:
        o.hide_render = False
    cam2 = bpy.data.objects.new("c2", bpy.data.cameras.new("c2"))
    cam2.data.type = "ORTHO"
    sc.collection.objects.link(cam2)
    sc.camera = cam2
    view = Vector((1.0, -1.1, 0.8)).normalized()
    for name, ob in (("HS_RainCollectorLeather", objs[4]),):
        for o in objs:
            o.hide_render = o is not ob
        pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        c = sum(pts, Vector()) / len(pts)
        cam2.location = c + view * 10
        cam2.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam2.matrix_world.inverted()
        loc = [inv @ p for p in pts]
        cam2.data.ortho_scale = 1.1 * max(max(p[k] for p in loc) - min(p[k] for p in loc) for k in (0, 1))
        sc.render.resolution_x = sc.render.resolution_y = mm.ICON * 4
        tmpi = os.path.join(OUT_ART, "_icon.png")
        sc.render.filepath = tmpi
        bpy.ops.render.render(write_still=True)
        mm.make_icon(tmpi, os.path.join(mm.ICON_DIR, f"Item_{name}.png"))
        os.remove(tmpi)
    print("[HS] tiles prontos")


main()
