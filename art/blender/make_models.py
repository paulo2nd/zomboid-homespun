"""Gera modelos low poly, texturas, icones e HS_models.txt do Homespun.

Rodar (background, sem abrir a interface):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P art/blender/make_models.py -- <raiz do projeto>

Saida:
  mod/42/media/models_X/WorldItems/HS_*.fbx     malhas (metros reais)
  mod/42/media/textures/WorldItems/HS_*.png     texturas 128x128 (atlas 2x2)
  mod/42/media/textures/Item_HS_*.png           icones 32x32 (Icon = HS_*)
  mod/42/media/scripts/HS_models.txt            definicoes model (gerado, nao editar a mao)
  art/renders/*.png                                  renders de conferencia
Limite: 300 triangulos por modelo (o script falha se passar).
"""
import sys, os, math, random, shutil, tempfile
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

ROOT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.getcwd()
MEDIA = os.path.join(ROOT, "mod/42/media")
MESH_DIR = os.path.join(MEDIA, "models_X/WorldItems")
TEX_DIR = os.path.join(MEDIA, "textures/WorldItems")
ICON_DIR = os.path.join(MEDIA, "textures")
RENDER_DIR = os.path.join(ROOT, "art/renders")
for d in (MESH_DIR, TEX_DIR, ICON_DIR, RENDER_DIR):
    os.makedirs(d, exist_ok=True)

MAX_TRIS = 300
TEX = 128   # textura 128x128, 4 quadrantes de 64x64
ICON = 32   # ponytail: 32x32 como no B41; trocar aqui se o B42 pedir outro tamanho
REGIONS = {0: (0.0, 0.5), 1: (0.5, 0.5), 2: (0.0, 0.0), 3: (0.5, 0.0)}

# ---------- texturas ----------
H = TEX // 2
_yy, _xx = np.mgrid[0:H, 0:H] / H
_r = np.hypot(_xx - 0.5, _yy - 0.5)


def blotch(rng, k=8):
    """Manchas organicas suaves: grade grossa aleatoria ampliada e borrada."""
    g = np.kron(rng.random((k, k)) - 0.5, np.ones((H // k, H // k)))
    for _ in range(3):
        g = (g + np.roll(g, 2, 0) + np.roll(g, -2, 0) + np.roll(g, 2, 1) + np.roll(g, -2, 1)) / 5
    return g


def pattern(kind, rng):
    n = rng.random((H, H)) - 0.5
    b = blotch(rng)
    return {
        "bark": 0.35 * 0.5 * np.sin(_xx * 40 + n * 6) + 0.4 * n,
        "grain": 0.12 * np.sin(_yy * 55 + np.sin(_xx * 6) * 2) + 0.2 * n,
        "rings": 0.15 * np.sin(_r * 70) + 0.16 * n,
        "weave": 0.12 * np.sin(_xx * 60) * np.sin(_yy * 60) + 0.5 * n,
        "noise": 0.25 * n,
        "lumps": 0.45 * b + 0.12 * n,
        "glow": 0.7 * n + 0.4 - 0.9 * _r,
        # voltas de pano ao redor do cabo (u segue o comprimento), com vinco escuro entre elas
        "wrap": (-0.5 * (np.sin(_xx * 3 * 2 * np.pi + n * 0.6) < -0.75)
                 + 0.1 * np.sin(_xx * 64) * np.sin(_yy * 64) + 0.35 * n),
    }[kind]


def make_atlas(pal):
    """pal: {regiao: (padrao, (r, g, b))}"""
    rng = np.random.default_rng(42)
    img = np.ones((TEX, TEX, 4))
    for reg, (kind, color) in pal.items():
        u0, v0 = REGIONS[reg]
        px = np.clip(np.array(color)[None, None, :] * (1 + pattern(kind, rng)[..., None]), 0, 1)
        img[int(v0 * TEX):int(v0 * TEX) + H, int(u0 * TEX):int(u0 * TEX) + H, :3] = px
    return img


def save_png(path, pixels, size):
    name = os.path.splitext(os.path.basename(path))[0]
    img = bpy.data.images.new(name, size, size, alpha=True)
    img.pixels = pixels.ravel().tolist()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


BARK = ("bark", (0.24, 0.17, 0.11))
WOOD = ("grain", (0.66, 0.50, 0.32))
END = ("rings", (0.72, 0.57, 0.38))
LEATHER = ("noise", (0.42, 0.26, 0.15))
TALLOW = ("noise", (0.90, 0.85, 0.68))
CLAY_FIRED = ("noise", (0.66, 0.36, 0.22))
CLAY_RAW = ("noise", (0.70, 0.62, 0.52))
P_WOOD = {0: BARK, 1: WOOD, 2: END, 3: ("weave", (0.55, 0.47, 0.33))}
# tocha: 0 casca do cabo, 1 pano com sebo (queimado na acesa), 2 ponta do cabo, 3 chama
P_TORCH = {0: BARK, 1: ("wrap", (0.80, 0.72, 0.52)), 2: END, 3: ("glow", (1.0, 0.62, 0.18))}

# ---------- malha ----------
def new_bm():
    bm = bmesh.new()
    return bm, bm.faces.layers.int.new("reg")


def face(bm, lay, verts, reg):
    f = bm.faces.new(verts)
    f[lay] = reg
    return f


def bridge(bm, lay, a, b, reg, closed=True):
    k = len(a) if closed else len(a) - 1
    return [face(bm, lay, (a[i], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i]), reg) for i in range(k)]


def ring_x(bm, n, r, x, arc=2 * math.pi, closed=True):
    """Anel no plano YZ na posicao x (eixo longo = X)."""
    cnt = n if closed else n + 1
    return [bm.verts.new((x, math.cos(arc * i / n) * r, math.sin(arc * i / n) * r)) for i in range(cnt)]


def lathe(bm, lay, prof, regs, n=8, z0=0.0, smooth=True):
    """Perfil (raio, z) girado em torno de Z. r=0 nas pontas vira leque."""
    rings = []
    for r, z in prof:
        if r == 0:
            rings.append(bm.verts.new((0, 0, z + z0)))
        else:
            rings.append([bm.verts.new((math.cos(2 * math.pi * i / n) * r,
                                        math.sin(2 * math.pi * i / n) * r, z + z0)) for i in range(n)])
    for a, b, reg in zip(rings, rings[1:], regs):
        if isinstance(a, list) and isinstance(b, list):
            for f in bridge(bm, lay, a, b, reg):
                f.smooth = smooth
        else:
            ringv, tip = (a, b) if isinstance(a, list) else (b, a)
            for i in range(n):
                face(bm, lay, (ringv[i], ringv[(i + 1) % n], tip), reg)
    return rings


def box(bm, lay, c, s, reg_side=1, reg_end=2):
    v = [bm.verts.new((c[0] + sx * s[0] / 2, c[1] + sy * s[1] / 2, c[2] + sz * s[2] / 2))
         for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    for idx, reg in (((0, 1, 3, 2), reg_end), ((4, 6, 7, 5), reg_end), ((0, 4, 5, 1), reg_side),
                     ((2, 3, 7, 6), reg_side), ((0, 2, 6, 4), reg_side), ((1, 5, 7, 3), reg_side)):
        face(bm, lay, [v[i] for i in idx], reg)
    return v


def finish(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    for e in bm.edges:  # laterais lisas, quina dura nas tampas e dobras fortes
        fs = e.link_faces
        if len(fs) == 2 and (fs[0].smooth != fs[1].smooth or fs[0].normal.angle(fs[1].normal, 0) > math.radians(50)):
            e.smooth = False
    return bm


def jitter(verts, amt, seed, axes=(0, 1, 2)):
    rnd = random.Random(seed)
    for v in verts:
        for k in axes:
            v.co[k] += rnd.uniform(-amt, amt)


def tube(bm, lay, pts, rad, n, reg, cap_regs=(None, None), closed=False, up=None):
    """Tubo liso de n lados seguindo os pontos; rad = raio unico ou lista; tampas retas opcionais.
    closed: fecha o laco (sem tampas). up: eixo fixo de referencia (evita torcer em lacos planos)."""
    pts = [Vector(p) for p in pts]
    N = len(pts)
    rings = []
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % N] - pts[i - 1]).normalized()
        else:
            t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector(up) if up else (Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0)))
        u = t.cross(ref).normalized()
        w = t.cross(u)
        r = rad[i] if isinstance(rad, (list, tuple)) else rad
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r)
                      for k in range(n)])
    for a, b in zip(rings, rings[1:] + (rings[:1] if closed else [])):
        for f in bridge(bm, lay, a, b, reg):
            f.smooth = True
    if closed:
        return rings
    if cap_regs[0] is not None:
        face(bm, lay, list(reversed(rings[0])), cap_regs[0])
    if cap_regs[1] is not None:
        face(bm, lay, rings[-1], cap_regs[1])
    return rings


def slab(bm, lay, outline, z0, z1, reg_side, reg_top, reg_bot=None, smooth=False):
    """Contorno 2D (x, y) extrudado de z0 a z1."""
    lo = [bm.verts.new((x, y, z0)) for x, y in outline]
    hi = [bm.verts.new((x, y, z1)) for x, y in outline]
    for f in bridge(bm, lay, lo, hi, reg_side):
        f.smooth = smooth
    face(bm, lay, hi, reg_top)
    face(bm, lay, list(reversed(lo)), reg_top if reg_bot is None else reg_bot)
    return lo + hi


# --- cunha de madeira: ~15 cm, gume fino, cabeca chanfrada e amassada de bater, casca no dorso ---
def wedge():
    bm, lay = new_bm()
    L, W, Hh = 0.15, 0.05, 0.04
    prof = [(0.0, 0.002), (0.005, 0.0), (L - 0.004, 0.0), (L + 0.002, 0.005), (L + 0.003, Hh - 0.007),
            (L - 0.006, Hh), (0.006, 0.006)]
    cx = sum(p[0] for p in prof) / len(prof)
    cz = sum(p[1] for p in prof) / len(prof)
    slices = []
    for y, k in ((-W / 2, 0.88), (-W / 2 + 0.004, 1.0), (W / 2 - 0.004, 1.0), (W / 2, 0.88)):  # chanfro lateral
        slices.append([bm.verts.new((cx + (x - cx) * k, y, cz + (z - cz) * k)) for x, z in prof])
    jitter([v for sl in slices for v in sl], 0.0008, 11)
    for a_, b_ in zip(slices, slices[1:]):
        fs = bridge(bm, lay, a_, b_, 1)
        fs[2][lay] = fs[3][lay] = 2   # cabeca de bater
        fs[4][lay] = 2
        fs[5][lay] = 0                # dorso com casca
    face(bm, lay, list(reversed(slices[0])), 1)
    face(bm, lay, slices[-1], 1)
    return finish(bm)


# --- prancha rachada: meia tora de 1,2 m, casca lisa e arqueada, face rachada irregular ---
def rough_plank():
    bm, lay = new_bm()
    L, R, N = 1.2, 0.12, 8
    xs = (0.0, 0.38, 0.8, L)
    rings = [ring_x(bm, N, R * (1.0, 1.04, 1.02, 0.97)[k], x, arc=math.pi, closed=False) for k, x in enumerate(xs)]
    bow = (0.0, 0.012, 0.01, 0.0)
    for k, r in enumerate(rings):  # semicirculo para baixo, face plana em cima, leve curva no comprimento
        for v in r:
            v.co.z = -abs(v.co.z) + R
            v.co.y += bow[k]
    jitter([v for r in rings for v in r], 0.004, 5, axes=(1, 2))
    for a_, b_ in zip(rings, rings[1:]):
        for f in bridge(bm, lay, a_, b_, 0, closed=False):
            f.smooth = True
        face(bm, lay, (a_[0], b_[0], b_[-1], a_[-1]), 1)
    face(bm, lay, rings[0], 2)
    face(bm, lay, list(reversed(rings[-1])), 2)
    return finish(bm)


# --- tocha de sebo: cabo de galho 8 lados (afinado e levemente torto) + enrolamento de pano
# 10 lados; a acesa ganha chama de icosaedro esticado. Laterais suaves, tampas com quina dura.
def smooth_sides(faces):
    for f in faces:
        f.smooth = True


def torch(lit=False):
    bm, lay = new_bm()
    # cabo: (x, raio, desvio lateral) -- base chanfrada, curva sutil no meio, sem tampa no topo (escondida)
    stick = []
    for x, r, dy in [(0.0, 0.010, 0.0), (0.012, 0.014, 0.0), (0.24, 0.016, 0.005), (0.46, 0.017, 0.0)]:
        ring = ring_x(bm, 8, r, x)
        for v in ring:
            v.co.y += dy
        stick.append(ring)
    for a, b in zip(stick, stick[1:]):
        smooth_sides(bridge(bm, lay, a, b, 0))
    face(bm, lay, list(reversed(stick[0])), 2)
    # enrolamento de pano encharcado de sebo
    wrap = [ring_x(bm, 10, r, x) for x, r in
            [(0.41, 0.019), (0.43, 0.033), (0.50, 0.038), (0.565, 0.034), (0.585, 0.022)]]
    for a, b in zip(wrap, wrap[1:]):
        smooth_sides(bridge(bm, lay, a, b, 1))
    face(bm, lay, list(reversed(wrap[0])), 1)
    if lit:  # topo fica dentro da chama: fecha reto
        face(bm, lay, wrap[-1], 1)
    else:    # topo abaulado de sebo
        tip = bm.verts.new((0.60, 0, 0))
        for i in range(10):
            face(bm, lay, (wrap[-1][i], wrap[-1][(i + 1) % 10], tip), 1)
    if lit:
        fl = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)["verts"]  # 80 tris
        for v in fl:
            x, y, z = v.co
            t = (x + 1) / 2                      # 0 na base, 1 na ponta
            w = 0.042 * (1 - 0.8 * t ** 1.3)    # afina para a ponta
            v.co = (0.56 + t * 0.21, y * w + 0.01 * t * t, z * w)  # ponta tombada de leve
        fset = {f for v in fl for f in v.link_faces}
        for f in fset:
            f[lay] = 3
        smooth_sides(fset)
    finish(bm)
    for e in bm.edges:  # quina dura onde face lisa encontra tampa
        if len(e.link_faces) == 2 and e.link_faces[0].smooth != e.link_faces[1].smooth:
            e.smooth = False
    # pivo no ponto de pegada (1/3 do cabo)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-0.18, 0, 0))
    return bm


def torch_lit():
    return torch(True)


def lay_along_x(bm):
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))


# --- cavilha: pino de 8 cm, 8 lados, ponta afiada, cabeca chanfrada ---
def peg():
    bm, lay = new_bm()
    rings = lathe(bm, lay, [(0, 0), (0.0022, 0.005), (0.0052, 0.018), (0.006, 0.07), (0.0066, 0.074),
                            (0.0052, 0.08), (0, 0.08)], [2, 1, 1, 1, 1, 2], n=8)
    jitter([v for r in rings[2:4] for v in r], 0.0004, 3, axes=(0, 1))
    finish(bm)
    lay_along_x(bm)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, 0.0066))
    return bm


# --- gordura animal: pedaco mole e liso, com veio de carne num lado ---
def animal_fat():
    bm, lay = new_bm()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.05)
    rnd = random.Random(7)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.3, v.co.y, v.co.z * 0.55 + 0.028)) * (1 + rnd.uniform(-0.1, 0.1))
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        f[lay] = 3 if c.x + 0.4 * c.y > 0.03 else 1
        f.smooth = True
    return finish(bm)


# --- sebo: bolacha derretida em forma, borda arredondada, topo liso brilhante ---
def tallow():
    bm, lay = new_bm()
    rings = lathe(bm, lay, [(0, 0), (0.044, 0), (0.049, 0.005), (0.05, 0.019), (0.047, 0.026), (0.04, 0.03),
                            (0, 0.031)], [2, 1, 1, 1, 3, 3], n=12)
    jitter([v for r in rings[1:-1] for v in r], 0.0012, 9, axes=(0, 1))
    return finish(bm)


# --- dobradica de couro: duas abas de couro de cantos cortados, presas por pegs,
# dobradas em volta de um pino de madeira ---
def leather_hinge():
    bm, lay = new_bm()
    for sgn in (-1, 1):
        out = [(0.008, -0.026), (0.075, -0.026), (0.085, -0.016), (0.085, 0.016), (0.075, 0.026), (0.008, 0.026)]
        out = [(x * sgn, y) for x, y in out]
        slab(bm, lay, out if sgn > 0 else list(reversed(out)), 0.0, 0.005, 1, 3)
        for px in (0.035, 0.065):  # cabecas das cavilhas que prendem a aba
            rr = lathe(bm, lay, [(0.0035, 0.0), (0.0035, 0.002), (0.0022, 0.0035), (0, 0.0037)], [0, 0, 0],
                       n=6, z0=0.005)
            for v in [v for r in rr for v in (r if isinstance(r, list) else [r])]:
                v.co.x += px * sgn
    tube(bm, lay, [(0, -0.026, 0.008), (0, 0.026, 0.008)], 0.0095, 8, 3, (3, 3))   # couro dobrado
    tube(bm, lay, [(0, -0.033, 0.008), (0, 0.033, 0.008)], 0.0045, 8, 2, (0, 0))   # pino
    return finish(bm)


# --- puxador de madeira: alca curvada de galho sobre duas sapatas chanfradas ---
def wooden_handle():
    bm, lay = new_bm()
    arc = [(-0.063, 0, 0.006), (-0.06, 0, 0.026), (-0.04, 0, 0.041), (0, 0, 0.046), (0.04, 0, 0.041),
           (0.06, 0, 0.026), (0.063, 0, 0.006)]
    tube(bm, lay, arc, [0.0085, 0.009, 0.0095, 0.01, 0.0095, 0.009, 0.0085], 8, 1)
    for sx in (-1, 1):
        out = [(-0.013, -0.009), (-0.009, -0.013), (0.009, -0.013), (0.013, -0.009),
               (0.013, 0.009), (0.009, 0.013), (-0.009, 0.013), (-0.013, 0.009)]
        slab(bm, lay, [(x + 0.063 * sx, y) for x, y in out], 0.0, 0.008, 2, 2)
    return finish(bm)


# --- tesoura de osso: duas laminas de osso afinadas, cabos com no de osso, amarradas no pivo ---
def bone_shears():
    bm, lay = new_bm()
    blade = [(-0.095, -0.008), (-0.085, -0.011), (0.0, -0.009), (0.06, -0.006), (0.1, 0.0),
             (0.06, 0.004), (0.0, 0.006), (-0.085, 0.009), (-0.095, 0.006)]
    for k, ang in enumerate((12, -12)):
        z0 = 0.002 + k * 0.006
        v = slab(bm, lay, blade, z0, z0 + 0.005, 1, 1, smooth=True)
        knob = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)["verts"]
        for kv in knob:
            kv.co = Vector((kv.co.x * 0.013 - 0.098, kv.co.y * 0.012, kv.co.z * 0.006 + z0 + 0.0025))
        for f in {f for kv in knob for f in kv.link_faces}:
            f[lay] = 2
            f.smooth = True
        bmesh.ops.rotate(bm, verts=v + knob, cent=(0.0, 0, 0), matrix=Matrix.Rotation(math.radians(ang), 3, "Z"))
    tube(bm, lay, [(0, 0, 0.0), (0, 0, 0.007), (0, 0, 0.015)], [0.009, 0.0115, 0.009], 8, 3, (3, 3))
    return finish(bm)


# --- panela de barro: ~24 cm, bojo arredondado, labio virado, duas alcas de pegar, conteudo ---
def clay_pot():
    bm, lay = new_bm()
    lathe(bm, lay, [(0, 0), (0.07, 0), (0.098, 0.022), (0.112, 0.06), (0.106, 0.098), (0.1, 0.11),
                    (0.118, 0.121), (0.112, 0.128), (0.099, 0.124), (0.093, 0.105), (0.1, 0.06),
                    (0.068, 0.018), (0, 0.016)],
          [2, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2], n=10)
    lathe(bm, lay, [(0, 0.085), (0.101, 0.085)], [3], n=10)  # superficie do conteudo
    for sx in (-1, 1):  # alcas
        v = box(bm, lay, (0.118 * sx, 0, 0.098), (0.026, 0.034, 0.01), 1, 1)
        for vv in v:
            if vv.co.x * sx > 0.12:
                vv.co.y *= 0.6
    return finish(bm)


# --- tampa selada: disco de madeira com pegador torneado, cordao de sebo vedando a borda ---
def sealed_lid():
    bm, lay = new_bm()
    lathe(bm, lay, [(0, 0), (0.04, 0), (0.047, 0.004), (0.048, 0.009), (0.043, 0.014), (0.037, 0.014),
                    (0.012, 0.016), (0.011, 0.024), (0.014, 0.028), (0.008, 0.031), (0, 0.031)],
          [1, 3, 3, 3, 3, 1, 0, 1, 1, 2], n=12)
    return finish(bm)


# --- cola de couro: tigelinha entalhada, cola ambar e graveto de mexer ---
def hide_glue():
    bm, lay = new_bm()
    lathe(bm, lay, [(0, 0), (0.028, 0), (0.038, 0.018), (0.041, 0.034), (0.036, 0.037), (0.032, 0.03),
                    (0.024, 0.012), (0, 0.012)], [1, 1, 1, 2, 2, 2, 2], n=10)
    lathe(bm, lay, [(0, 0.026), (0.0335, 0.026)], [3], n=10)
    tube(bm, lay, [(0.006, 0.0, 0.02), (0.02, 0.004, 0.05), (0.032, 0.006, 0.075)], 0.0028, 6, 0, (None, 2))
    return finish(bm)


# --- vela de sebo: 11 cm, escorrida e torta, cratera derretida no topo, pavio; a acesa ganha chama ---
def tallow_candle(lit=False):
    bm, lay = new_bm()
    rings = lathe(bm, lay, [(0, 0), (0.013, 0), (0.0128, 0.03), (0.0122, 0.07), (0.012, 0.1), (0.0105, 0.108),
                            (0.006, 0.104), (0.0015, 0.106), (0.0015, 0.12), (0, 0.122)],
                  [1, 1, 1, 1, 1, 2, 2, 3, 3], n=8)
    rnd = random.Random(4)
    for r in rings[2:5]:  # escorridos de sebo
        for i in (1, 2, 5):
            r[i].co.x *= 1.12 + rnd.uniform(0, 0.08)
            r[i].co.y *= 1.12 + rnd.uniform(0, 0.08)
    jitter([v for r in rings[1:6] for v in r], 0.0005, 8, axes=(0, 1))
    if lit:
        fl = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)["verts"]
        for v in fl:
            x, y, z = v.co
            t = (z + 1) / 2
            w = 0.0065 * (1 - 0.85 * t ** 1.3)
            v.co = (x * w + 0.0015 * t * t, y * w, 0.114 + t * 0.03)
        for f in {f for v in fl for f in v.link_faces}:
            f[lay] = 0
            f.smooth = True
    return finish(bm)


def tallow_candle_lit():
    return tallow_candle(True)


# --- cantil de couro 0,5 L: bolsa achatada, gargalo amarrado com barbante, rolha de madeira ---
def leather_canteen():
    bm, lay = new_bm()
    lathe(bm, lay, [(0, 0), (0.04, 0.004), (0.062, 0.04), (0.064, 0.08), (0.055, 0.12), (0.032, 0.15),
                    (0.016, 0.158), (0.016, 0.166), (0.0195, 0.168), (0.0195, 0.175), (0.016, 0.177),
                    (0.015, 0.181), (0.017, 0.192), (0.012, 0.198), (0, 0.199)],
          [1, 1, 1, 1, 1, 1, 1, 3, 3, 3, 1, 2, 2, 0], n=8)
    for v in bm.verts:
        if v.co.z < 0.155:
            v.co.y *= 0.55  # achatado como bolsa
    return finish(bm)


def torch_hand(lit=False):
    """Tocha para a mao, no padrao das armas vanilla (Plank, LargeBranch): origem na pegada,
    cabo ao longo do +Y do jogo (+Z no Blender, que o FBX exporta como Y para cima), chama na ponta."""
    bm = torch(lit)
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "Y"))
    return bm


def to_hand(bm, grip):
    """Malha deitada em X (chao) -> malha de mao no padrao das armas vanilla: origem na pegada, ao longo de +Y do jogo."""
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-grip, 0, 0))
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "Y"))
    return bm


# ===== Lote 5 (2026-12-04): substitutos dos metais da rodada 2 de forja (gaps/07-forja-rodada-2.md) =====

# --- forquilha de abate (gambrel): galho em Y descascado, pontas entalhadas, amarracao no garfo ---
def wooden_gambrel():
    bm, lay = new_bm()
    R = 0.022
    tube(bm, lay, [(0.0, 0, R), (0.16, 0.004, R), (0.3, 0, R)], [0.02, 0.022, 0.024], 8, 0, (2, None))
    for sy in (-1, 1):
        rings = tube(bm, lay, [(0.28, 0, R), (0.4, 0.06 * sy, R), (0.52, 0.12 * sy, R), (0.6, 0.15 * sy, R)],
                     [0.021, 0.018, 0.015, 0.013], 8, 1, (None, 2))
        for f in {f for v in rings[-1] for f in v.link_faces if len(f.verts) == 4}:
            f[lay] = 2  # ponta entalhada (madeira clara de corte)
    tube(bm, lay, [(0.25, 0, R), (0.28, 0, R), (0.31, 0, R)], [0.026, 0.029, 0.026], 8, 3, (3, 3))
    return finish(bm)


# --- fivela de osso: aro arredondado de osso com pino (lingueta) ---
def bone_buckle():
    bm, lay = new_bm()
    W, Hh, c, z = 0.026, 0.019, 0.006, 0.0035
    loop = []
    for cx, cy, a0 in ((W, Hh, 0), (-W, Hh, 90), (-W, -Hh, 180), (W, -Hh, 270)):
        for k in range(3):
            a = math.radians(a0 + 45 * k)
            loop.append((cx - math.copysign(c, cx) + c * math.cos(a), cy - math.copysign(c, cy) + c * math.sin(a), z))
    tube(bm, lay, loop, 0.0035, 6, 1, closed=True, up=(0, 0, 1))
    tube(bm, lay, [(-W + 0.001, 0, z + 0.001), (0.0, 0, z + 0.003), (W + 0.004, 0, z + 0.002)],
         [0.0026, 0.0022, 0.0016], 6, 2, (None, 2))
    return finish(bm)


# --- pinca de vidreiro (jacks): duas hastes de madeira verde unidas numa mola, pontas chamuscadas ---
def wooden_jacks():
    bm, lay = new_bm()
    for sy in (-1, 1):
        rings = tube(bm, lay, [(0.0, 0.012 * sy, 0.008), (0.12, 0.016 * sy, 0.008), (0.26, 0.009 * sy, 0.007),
                               (0.34, 0.004 * sy, 0.006)], [0.008, 0.0075, 0.006, 0.004], 6, 1, (None, 2))
        for f in {f for v in rings[-1] for f in v.link_faces if len(f.verts) == 4}:
            f[lay] = 2  # ponta chamuscada no vidro quente
    slab(bm, lay, [(-0.02, -0.02), (0.02, -0.02), (0.025, 0.0), (0.02, 0.02), (-0.02, 0.02), (-0.026, 0.0)],
         0.0, 0.016, 0, 0, smooth=True)  # bloco da mola, com casca
    tube(bm, lay, [(0.03, 0, 0.008), (0.045, 0, 0.008), (0.06, 0, 0.008)], [0.022, 0.024, 0.022], 8, 3, (3, 3))
    return finish(bm)


# --- enxada de pedra: cabo de galho, lamina de pedra lascada amarrada com couro cru ---
def stone_hoe():
    bm, lay = new_bm()
    R = 0.017
    tube(bm, lay, [(0.0, 0, R), (0.012, 0, R), (0.5, 0.006, R), (1.0, 0, R)], [0.013, 0.016, 0.017, 0.018], 8, 0,
         (2, 2))
    blade = slab(bm, lay, [(0.92, 0.014), (1.01, 0.014), (1.06, -0.19), (1.02, -0.225), (0.9, -0.225),
                           (0.865, -0.19)], R - 0.01, R + 0.01, 2, 1)
    for v in blade:  # gume afinado e faces lascadas
        if v.co.y < -0.2:
            v.co.z = R + (v.co.z - R) * 0.25
    jitter(blade, 0.003, 21)
    tube(bm, lay, [(0.9, 0, R), (0.95, 0, R), (1.0, 0, R)], [0.024, 0.027, 0.024], 8, 3, (3, 3))
    return finish(bm)


def stone_hoe_hand():
    return to_hand(stone_hoe(), 0.3)


# --- assadeira de barro: travessa retangular rasa, cantos arredondados, parede grossa ---
def rrect(bm, w, h, r, z):
    pts = []
    for cx, cy, a0 in ((w, h, 0), (-w, h, 90), (-w, -h, 180), (w, -h, 270)):
        for k in range(3):
            a = math.radians(a0 + 45 * k)
            pts.append(bm.verts.new((cx - math.copysign(r, cx) + r * math.cos(a),
                                     cy - math.copysign(r, cy) + r * math.sin(a), z)))
    return pts


def clay_baking_tray():
    bm, lay = new_bm()
    W, Hh = 0.15, 0.11
    rings = [rrect(bm, W - 0.008, Hh - 0.008, 0.02, 0.0), rrect(bm, W, Hh, 0.028, 0.035),
             rrect(bm, W - 0.003, Hh - 0.003, 0.026, 0.042), rrect(bm, W - 0.012, Hh - 0.012, 0.02, 0.04),
             rrect(bm, W - 0.018, Hh - 0.018, 0.016, 0.01)]
    jitter([v for r in rings[1:4] for v in r], 0.0012, 31, axes=(2,))
    for a_, b_, reg in zip(rings, rings[1:], (1, 1, 2, 2)):
        for f in bridge(bm, lay, a_, b_, reg):
            f.smooth = True
    face(bm, lay, list(reversed(rings[0])), 3)
    face(bm, lay, rings[-1], 2)
    return finish(bm)


# --- frigideira de barro: prato fundo de borda baixa com cabo macico de barro ---
def clay_frying_pan():
    bm, lay = new_bm()
    lathe(bm, lay, [(0, 0), (0.075, 0), (0.1, 0.022), (0.108, 0.036), (0.1, 0.039), (0.092, 0.014), (0, 0.011)],
          [3, 1, 1, 2, 2, 2], n=12)
    tube(bm, lay, [(0.095, 0, 0.026), (0.15, 0, 0.034), (0.21, 0, 0.04)], [0.013, 0.012, 0.011], 8, 1, (None, 1))
    return finish(bm)


# --- alavanca de madeira dura: barra octogonal levemente curva, ponta achatada em cunha ---
def wooden_lever():
    bm, lay = new_bm()
    pts = [(0.0, 0, 0.02), (0.012, 0, 0.02), (0.3, 0.007, 0.02), (0.56, 0, 0.02), (0.64, 0, 0.019),
           (0.7, 0, 0.016)]
    rings = tube(bm, lay, pts, [0.015, 0.019, 0.02, 0.019, 0.016, 0.012], 8, 1, (0, 2))
    for k, (sz, sy) in ((4, (0.7, 1.1)), (5, (0.22, 1.35))):  # achata a ponta em cunha
        c = Vector(pts[k])
        for v in rings[k]:
            v.co.z = c.z + (v.co.z - c.z) * sz
            v.co.y = c.y + (v.co.y - c.y) * sy
    for f in {f for v in rings[4] + rings[5] for f in v.link_faces if len(f.verts) == 4}:
        f[lay] = 2
    return finish(bm)


def wooden_lever_hand():
    return to_hand(wooden_lever(), 0.12)


# --- pente de osso afiado para tosquia: placa larga de osso (escapula) com dentes longos afiados,
#     cabo de madeira amarrado com couro no dorso. Grande, para abrir o velo, nao pente de cabelo ---
def bone_shearing_comb(head=False):
    """head=True: so a placa de osso com os dentes (HS_BoneShearingCombHead), sem cabo nem amarracao."""
    bm, lay = new_bm()
    W, T = 0.085, 0.009                       # meia largura e espessura da placa
    spine = [(-W, 0.0), (-W + 0.006, -0.008), (W - 0.006, -0.008), (W, 0.0), (W - 0.01, 0.03),
             (0.03, 0.042), (-0.03, 0.042), (-W + 0.01, 0.03)]
    v = slab(bm, lay, spine, 0.0, T, 1, 1, smooth=True)
    jitter(v, 0.0015, 7, axes=(0, 1))
    n = 9
    for k in range(n):                        # dentes afinando ate a ponta, levemente desencontrados
        x = -W + 0.012 + k * (2 * W - 0.024) / (n - 1)
        L = 0.068 + (0.006 if k % 2 else 0.0) - abs(k - (n - 1) / 2) * 0.003
        w = 0.0062
        tooth = [(x - w, -0.006), (x + w, -0.006), (x + 0.0012, -L), (x - 0.0012, -L)]
        tv = slab(bm, lay, tooth, 0.0012, T - 0.0012, 2, 2)
        for tvv in tv:                        # ponta mais fina tambem na espessura
            if tvv.co.y < -L + 0.001:
                tvv.co.z = T / 2 + (tvv.co.z - T / 2) * 0.35
    if head:
        return finish(bm)
    tube(bm, lay, [(0, 0.03, T + 0.008), (0, 0.075, T + 0.011), (0, 0.13, T + 0.012)],
         [0.011, 0.0105, 0.0095], 6, 0, (0, 0))                     # cabo (SmallHandle)
    tube(bm, lay, [(0, 0.022, T + 0.007), (0, 0.032, T + 0.006), (0, 0.044, T + 0.006), (0, 0.056, T + 0.008)],
         [0.0135, 0.0155, 0.0155, 0.013], 8, 3, (3, 3))             # tira de couro enrolada na juncao
    return finish(bm)


# ===== v0.4 (2026-12-07): tenaz reforcada, lamparina de barro, conserva na gordura =====

def flame(bm, lay, base, h, w, reg=0):
    """Chama de icosaedro esticado em Z, afinando e tombando de leve na ponta."""
    fl = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)["verts"]
    for v in fl:
        x, y, z = v.co
        t = (z + 1) / 2
        r = w * (1 - 0.8 * t ** 1.3)
        v.co = (base[0] + x * r + 0.15 * w * t * t, base[1] + y * r, base[2] + t * h)
    for f in {f for v in fl for f in v.link_faces}:
        f[lay] = reg
        f.smooth = True


# --- tenaz reforcada: dois bracos de galho entalhados, cruzados numa cavilha, pivo amarrado com couro ---
def reinforced_tongs():
    bm, lay = new_bm()
    for s_ in (-1, 1):
        rings = tube(bm, lay, [(0.0, 0.03 * s_, 0.012), (0.12, 0.022 * s_, 0.012 + 0.002 * s_),
                               (0.2, 0.0, 0.012 + 0.005 * s_), (0.27, -0.013 * s_, 0.012 + 0.003 * s_),
                               (0.33, -0.012 * s_, 0.012)], [0.008, 0.0085, 0.009, 0.007, 0.005], 6, 1, (2, 2))
        for f in {f for v in rings[-1] for f in v.link_faces if len(f.verts) == 4}:
            f[lay] = 2  # ponta da boca chamuscada
        for f in {f for v in rings[0] for f in v.link_faces if len(f.verts) == 4}:
            f[lay] = 0  # cabo com casca
    tube(bm, lay, [(0.2, 0, -0.004), (0.2, 0, 0.012), (0.2, 0, 0.028)], [0.004, 0.0042, 0.0048], 6, 2, (2, 2))  # cavilha
    tube(bm, lay, [(0.172, 0, 0.012), (0.186, 0, 0.012), (0.2, 0, 0.012)], [0.016, 0.018, 0.016], 8, 3, (3, 3))
    return finish(bm)


# --- lamparina de barro (candeia): tigelinha com bico de pavio e alca; a acesa tem chama no bico ---
def clay_oil_lamp(lit=False):
    bm, lay = new_bm()
    rings = lathe(bm, lay, [(0, 0), (0.028, 0), (0.04, 0.011), (0.045, 0.024), (0.041, 0.028), (0.036, 0.019),
                            (0.025, 0.01), (0, 0.009)], [1, 1, 1, 1, 2, 2, 2], n=10)
    for r in rings[2:6]:  # puxa o bico para a frente (+X)
        for v in r:
            a = math.atan2(v.co.y, v.co.x)
            if abs(a) < 0.7:
                k = 1 - abs(a) / 0.7
                v.co.x *= 1 + 0.55 * k
                v.co.y *= 1 - 0.45 * k
    lathe(bm, lay, [(0, 0.018), (0.038, 0.018)], [3], n=10)  # sebo/oleo
    tube(bm, lay, [(-0.04, 0, 0.022), (-0.056, 0, 0.03), (-0.063, 0, 0.018), (-0.05, 0, 0.008)],
         0.0045, 6, 1, (1, 1))  # alca
    tube(bm, lay, [(0.045, 0, 0.02), (0.062, 0, 0.026), (0.07, 0, 0.033)], 0.003, 4, 3, (None, 3))  # pavio
    if lit:
        flame(bm, lay, (0.07, 0, 0.03), 0.045, 0.009)
    return finish(bm)


# --- conserva na gordura: pote de vidro com legumes, camada branca de sebo e tampa de madeira ---
LAMP_HAND_YAW = 180  # teste 2026-12-07: com 0 o bico ficava para tras; giro (graus, em torno do eixo vertical) para apontar o bico para a frente; ajustar no teste


def clay_oil_lamp_hand(lit=False):
    """Lamparina para a mao, na pose da tocha (HoldingUmbrella, braco dobrado a 90 graus):
    mesma malha em pe, origem na alca (onde a mao segura), attachment Prop2 igual ao da tocha."""
    bm = clay_oil_lamp(lit)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0.06, 0, -0.005))  # alca na mao, corpo acima da pegada
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(LAMP_HAND_YAW), 3, "Z"))
    return bm


def confit_jar(open_=False):
    bm, lay = new_bm()
    if open_:  # sem tampa nem sebo: boca aberta mostrando os legumes
        lathe(bm, lay, [(0, 0), (0.034, 0), (0.038, 0.008), (0.038, 0.08), (0.034, 0.094), (0.03, 0.104),
                        (0.03, 0.112), (0.026, 0.112), (0.026, 0.1), (0.033, 0.082), (0, 0.082)],
              [2, 1, 1, 2, 2, 2, 2, 2, 2, 1], n=10)
    else:
        lathe(bm, lay, [(0, 0), (0.034, 0), (0.038, 0.008), (0.038, 0.07), (0.038, 0.084), (0.034, 0.094),
                        (0.03, 0.104), (0.03, 0.11), (0.035, 0.111), (0.036, 0.12), (0.03, 0.124), (0, 0.125)],
              [2, 1, 1, 3, 2, 2, 2, 0, 0, 0, 0], n=10)
    return finish(bm)


# (mesh, funcao) e (item, mesh, paleta). Variantes do mesmo mesh so trocam textura.
MESHES = {
    "HS_WoodenWedge": wedge, "HS_RoughPlank": rough_plank, "HS_TallowTorch": torch,
    "HS_WoodenPeg": peg, "HS_AnimalFat": animal_fat, "HS_Tallow": tallow,
    "HS_LeatherHinge": leather_hinge,
    "HS_WoodenHandle": wooden_handle, "HS_BoneShears": bone_shears,
    "HS_ClayCookingPot": clay_pot, "HS_SealedLid": sealed_lid, "HS_HideGlue": hide_glue,
    "HS_TallowTorch_Hand": torch_hand, "HS_TallowTorchLit": torch_lit,
    "HS_TallowTorchLit_Hand": lambda: torch_hand(True),
    "HS_TallowCandle": tallow_candle, "HS_TallowCandleLit": tallow_candle_lit,
    "HS_LeatherCanteen": leather_canteen,
    "HS_WoodenGambrel": wooden_gambrel, "HS_BoneBuckle": bone_buckle, "HS_WoodenJacks": wooden_jacks,
    "HS_StoneHoe": stone_hoe, "HS_StoneHoe_Hand": stone_hoe_hand,
    "HS_ClayBakingTray": clay_baking_tray, "HS_ClayFryingPan": clay_frying_pan,
    "HS_WoodenLever": wooden_lever, "HS_WoodenLever_Hand": wooden_lever_hand,
    "HS_BoneShearingComb": bone_shearing_comb, "HS_BoneShearingCombHead": lambda: bone_shearing_comb(True),
    "HS_ReinforcedWoodenTongs": reinforced_tongs,
    "HS_ClayOilLamp": clay_oil_lamp, "HS_ClayOilLampLit": lambda: clay_oil_lamp(True),
    "HS_ClayOilLamp_Hand": clay_oil_lamp_hand, "HS_ClayOilLampLit_Hand": lambda: clay_oil_lamp_hand(True),
    "HS_ConfitJar": confit_jar, "HS_ConfitJar_Open": lambda: confit_jar(True),
}
# Modelos de mao: (model, mesh, textura, scale). Sem Prop1 (a malha ja esta no espaco do osso, como as armas);
# Prop2 copiado do model Plank em vanilla-ref/scripts/generated/models_weapons.txt.
HAND_MODELS = [
    ("HS_TallowTorch_Hand", "HS_TallowTorch_Hand", "HS_TallowTorch", 0.7),  # Paulo: tocha 30% menor
    ("HS_TallowTorchLit_Hand", "HS_TallowTorchLit_Hand", "HS_TallowTorchLit", 0.7),
    ("HS_StoneHoe_Hand", "HS_StoneHoe_Hand", "HS_StoneHoe", 0.6),  # 0,64 m na mao, como a Plank vanilla (0,56 m)
    ("HS_WoodenLever_Hand", "HS_WoodenLever_Hand", "HS_WoodenLever", 0.7),
    ("HS_ClayOilLamp_Hand", "HS_ClayOilLamp_Hand", "HS_ClayOilLamp", 1.0),        # pose da tocha
    ("HS_ClayOilLampLit_Hand", "HS_ClayOilLampLit_Hand", "HS_ClayOilLampLit", 1.0),
]
# Attachments especiais por model de mao (o padrao e o Prop2 da Plank, usado pela tocha).
# A lamparina usa o padrao: pose da tocha (HoldingUmbrella). A tentativa com a rotacao do
# Lantern_Hurricane_HandleUp (pose holdingbag) deixou a lamparina virada para tras (teste do Paulo, 2026-12-07).
HAND_ATTACH = {}
# Export FBX_SCALE_ALL + bake_space_transform: no identidade, vertices em metros, Y para cima.
# Testes de 2026-12-02 foram inconsistentes (provavel cache de malha sem reiniciar o jogo). Mao em metros, como as armas.
# Vanilla (vanilla-ref/models/*.x): frame identidade, metros, Y para cima, como o nosso export.
# Mas o vanilla encolhe itens compridos: Plank.x tem 0,56 m (tabua real ~2,4 m), Candle.x 0,12 m.
# Itens pequenos ficam em tamanho real; a prancha rachada (1,2 m) vai para a escala da Plank.
SCALES = {"HS_RoughPlank": 0.5, "HS_TallowTorch": 0.7, "HS_TallowTorchLit": 0.7,
          # lote 5 calibrado pelo vanilla (Plank.x 0,56 m, Log.x 0,31 m) e pela tocha (0,42 m efetivos)
          "HS_WoodenGambrel": 0.6, "HS_StoneHoe": 0.5, "HS_WoodenLever": 0.7, "HS_WoodenJacks": 0.8,
          "HS_ClayBakingTray": 0.85, "HS_ClayBakingTrayUnfired": 0.85,
          "HS_ClayFryingPan": 0.85, "HS_ClayFryingPanUnfired": 0.85}
HAND_PROP2 = ("-0.0131 -0.0221 0.0007", "0.0 -86.9102 0.0")
GRASS = ("noise", (0.3, 0.4, 0.2))
ITEMS = [
    ("HS_WoodenWedge", "HS_WoodenWedge", {0: BARK, 1: WOOD, 2: ("rings", (0.55, 0.42, 0.29)), 3: WOOD}),
    ("HS_RoughPlank", "HS_RoughPlank", {0: BARK, 1: ("grain", (0.74, 0.58, 0.38)), 2: END, 3: WOOD}),
    ("HS_TallowTorch", "HS_TallowTorch", P_TORCH),
    ("HS_TallowTorchLit", "HS_TallowTorchLit", {**P_TORCH, 1: ("wrap", (0.42, 0.38, 0.33)),
                                                3: ("glow", (1.0, 0.62, 0.18))}),
    ("HS_WoodenPeg", "HS_WoodenPeg", {0: BARK, 1: ("grain", (0.76, 0.62, 0.42)), 2: ("rings", (0.6, 0.46, 0.3)),
                                      3: WOOD}),
    ("HS_AnimalFat", "HS_AnimalFat", {0: TALLOW, 1: ("lumps", (0.94, 0.88, 0.78)), 2: TALLOW,
                                      3: ("lumps", (0.72, 0.3, 0.28))}),
    ("HS_Tallow", "HS_Tallow", {0: TALLOW, 1: ("lumps", (0.86, 0.8, 0.62)), 2: ("noise", (0.75, 0.68, 0.5)),
                                3: ("noise", (0.97, 0.93, 0.8))}),
    ("HS_LeatherHinge", "HS_LeatherHinge", {0: END, 1: LEATHER, 2: WOOD, 3: ("noise", (0.3, 0.18, 0.1))}),
    ("HS_WoodenHandle", "HS_WoodenHandle", {0: BARK, 1: ("grain", (0.62, 0.45, 0.28)), 2: ("rings", (0.5, 0.37, 0.24)),
                                            3: WOOD}),
    ("HS_BoneShears", "HS_BoneShears", {0: LEATHER, 1: ("noise", (0.9, 0.86, 0.74)), 2: ("lumps", (0.8, 0.74, 0.6)),
                                        3: ("wrap", (0.38, 0.24, 0.13))}),
    ("HS_ClayCookingPotUnfired", "HS_ClayCookingPot", {0: CLAY_RAW, 1: CLAY_RAW,
                                                       2: ("noise", (0.6, 0.53, 0.44)),
                                                       3: ("noise", (0.6, 0.53, 0.44))}),
    ("HS_ClayCookingPot", "HS_ClayCookingPot", {0: CLAY_FIRED, 1: CLAY_FIRED,
                                                2: ("noise", (0.45, 0.24, 0.15)),
                                                3: ("noise", (0.42, 0.22, 0.14))}),
    ("HS_ClayPotSoup", "HS_ClayCookingPot", {0: CLAY_FIRED, 1: CLAY_FIRED,
                                             2: ("noise", (0.45, 0.24, 0.15)),
                                             3: ("lumps", (0.85, 0.6, 0.28))}),
    ("HS_ClayPotStew", "HS_ClayCookingPot", {0: CLAY_FIRED, 1: CLAY_FIRED,
                                             2: ("noise", (0.45, 0.24, 0.15)),
                                             3: ("lumps", (0.5, 0.3, 0.16))}),
    ("HS_SealedLid", "HS_SealedLid", {0: ("grain", (0.5, 0.36, 0.22)), 1: WOOD, 2: END, 3: ("lumps", (0.93, 0.88, 0.72))}),
    ("HS_TallowCandle", "HS_TallowCandle", {0: ("glow", (1.0, 0.65, 0.2)), 1: ("lumps", (0.9, 0.85, 0.68)),
                                            2: ("noise", (0.97, 0.93, 0.8)), 3: ("noise", (0.2, 0.15, 0.1))}),
    ("HS_TallowCandleLit", "HS_TallowCandleLit", {0: ("glow", (1.0, 0.65, 0.2)), 1: ("lumps", (0.9, 0.85, 0.68)),
                                                  2: ("noise", (0.97, 0.9, 0.72)), 3: ("noise", (0.08, 0.06, 0.05))}),
    ("HS_LeatherCanteen", "HS_LeatherCanteen", {0: END, 1: ("lumps", (0.44, 0.27, 0.15)), 2: WOOD,
                                                3: ("wrap", (0.7, 0.58, 0.36))}),
    ("HS_WoodenGambrel", "HS_WoodenGambrel", {0: BARK, 1: ("grain", (0.72, 0.57, 0.38)),
                                              2: ("rings", (0.8, 0.66, 0.46)), 3: ("wrap", (0.6, 0.48, 0.3))}),
    ("HS_BoneBuckle", "HS_BoneBuckle", {0: TALLOW, 1: ("lumps", (0.9, 0.86, 0.74)), 2: ("noise", (0.78, 0.72, 0.6)),
                                        3: TALLOW}),
    ("HS_WoodenJacks", "HS_WoodenJacks", {0: ("bark", (0.3, 0.34, 0.2)), 1: ("grain", (0.8, 0.76, 0.56)),
                                          2: ("noise", (0.13, 0.1, 0.08)), 3: ("wrap", (0.38, 0.24, 0.13))}),
    ("HS_StoneHoe", "HS_StoneHoe", {0: BARK, 1: ("lumps", (0.5, 0.46, 0.4)), 2: ("noise", (0.62, 0.58, 0.5)),
                                    3: ("wrap", (0.5, 0.36, 0.22))}),
    ("HS_ClayBakingTrayUnfired", "HS_ClayBakingTray", {0: CLAY_RAW, 1: CLAY_RAW, 2: ("noise", (0.6, 0.53, 0.44)),
                                                       3: ("noise", (0.6, 0.53, 0.44))}),
    ("HS_ClayBakingTray", "HS_ClayBakingTray", {0: CLAY_FIRED, 1: CLAY_FIRED, 2: ("noise", (0.45, 0.24, 0.15)),
                                                3: ("lumps", (0.3, 0.17, 0.11))}),
    ("HS_ClayFryingPanUnfired", "HS_ClayFryingPan", {0: CLAY_RAW, 1: CLAY_RAW, 2: ("noise", (0.6, 0.53, 0.44)),
                                                     3: ("noise", (0.6, 0.53, 0.44))}),
    ("HS_ClayFryingPan", "HS_ClayFryingPan", {0: CLAY_FIRED, 1: CLAY_FIRED, 2: ("noise", (0.4, 0.21, 0.13)),
                                              3: ("lumps", (0.3, 0.17, 0.11))}),
    ("HS_WoodenLever", "HS_WoodenLever", {0: ("rings", (0.5, 0.36, 0.22)), 1: ("grain", (0.5, 0.35, 0.21)),
                                          2: ("grain", (0.62, 0.47, 0.3)), 3: WOOD}),
    ("HS_HideGlue", "HS_HideGlue", {0: BARK, 1: WOOD, 2: END, 3: ("noise", (0.6, 0.38, 0.12))}),
    ("HS_BoneShearingComb", "HS_BoneShearingComb", {0: WOOD, 1: ("lumps", (0.88, 0.83, 0.7)),
                                                    2: ("noise", (0.93, 0.9, 0.8)),
                                                    3: ("wrap", (0.42, 0.26, 0.15))}),  # tira de couro enrolada
    ("HS_BoneShearingCombHead", "HS_BoneShearingCombHead", {0: WOOD, 1: ("lumps", (0.88, 0.83, 0.7)),
                                                            2: ("noise", (0.93, 0.9, 0.8)), 3: WOOD}),
    ("HS_ReinforcedWoodenTongs", "HS_ReinforcedWoodenTongs", {0: BARK, 1: ("grain", (0.72, 0.58, 0.38)),
                                                              2: ("noise", (0.14, 0.1, 0.08)),
                                                              3: ("wrap", (0.42, 0.26, 0.15))}),
    ("HS_ClayOilLampUnfired", "HS_ClayOilLamp", {0: ("glow", (1.0, 0.65, 0.2)), 1: CLAY_RAW, 2: ("noise", (0.6, 0.53, 0.44)), 3: ("noise", (0.6, 0.53, 0.44))}),  # crua: sem sebo
    ("HS_ClayOilLamp", "HS_ClayOilLamp", {0: ("glow", (1.0, 0.65, 0.2)), 1: CLAY_FIRED, 2: ("noise", (0.45, 0.24, 0.15)), 3: ("noise", (0.45, 0.24, 0.15))}),  # apagada: sai do forno vazia
    ("HS_ClayOilLampLit", "HS_ClayOilLampLit", {0: ("glow", (1.0, 0.65, 0.2)), 1: CLAY_FIRED, 2: ("noise", (0.45, 0.24, 0.15)), 3: ("lumps", (0.6, 0.45, 0.2))}),  # sebo derretido e pavio
    ("HS_ConfitJar", "HS_ConfitJar", {0: ("grain", (0.58, 0.43, 0.27)), 1: ("lumps", (0.62, 0.5, 0.25)), 2: ("noise", (0.42, 0.5, 0.42)), 3: ("lumps", (0.93, 0.9, 0.8))}),
    ("HS_ConfitJar_Open", "HS_ConfitJar_Open", {0: ("grain", (0.58, 0.43, 0.27)), 1: ("lumps", (0.62, 0.5, 0.25)), 2: ("noise", (0.42, 0.5, 0.42)), 3: ("lumps", (0.93, 0.9, 0.8))}),
]

# Itens que usam a MALHA VANILLA (chamada pelo nome, nao distribuimos a malha) com textura vanilla recolorida.
# item: (malha vanilla em WorldItems, fbx e png em vanilla-ref/models, scale do model vanilla, tinta RGB)
VANILLA = {
    "HS_TreatedTwine": ("Twine", "Twine", "Twine", 0.6, (0.92, 0.72, 0.42)),  # barbante encerado com sebo: cor de mel
}
VREF = os.path.join(ROOT, "vanilla-ref/models")


def tint_png(src, dst, color):
    img = bpy.data.images.load(src)
    w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)
    lum = px[..., :3] @ np.array((0.299, 0.587, 0.114))
    lum = np.clip((lum - lum.mean()) * 1.2 + 0.62, 0, 1)  # mais contraste e um tom mais escuro, de cera
    out = px.copy()
    out[..., :3] = lum[..., None] * np.array(color)[None, None, :]
    name = os.path.splitext(os.path.basename(dst))[0]
    o = bpy.data.images.new(name, w, h, alpha=True)
    o.pixels = out.ravel().tolist()
    o.filepath_raw = dst
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(img)
    return o


def import_vanilla(item):
    mesh, fbx, _, _, _ = VANILLA[item]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(VREF, fbx + ".fbx"))
    ob = [o for o in bpy.data.objects if o not in before][0]
    mat = bpy.data.materials.new(item)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


def uv_faces(bm):
    """Projeta cada face no quadrante dela (projecao pelo eixo dominante da normal)."""
    uv = bm.loops.layers.uv.verify()
    lay = bm.faces.layers.int["reg"]
    m = 0.03
    for f in bm.faces:
        u0, v0 = REGIONS[f[lay]]
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != ax]
        pts = [(l.vert.co[a], l.vert.co[b]) for l in f.loops]
        mins = [min(p[k] for p in pts) for k in (0, 1)]
        span = max(max(p[k] for p in pts) - mins[k] for k in (0, 1)) or 1
        for l, (pa, pb) in zip(f.loops, pts):
            l[uv].uv = (u0 + m + (pa - mins[0]) / span * (0.5 - 2 * m),
                        v0 + m + (pb - mins[1]) / span * (0.5 - 2 * m))


def make_obj(name, bm):
    bm.normal_update()
    uv_faces(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(mat)
    return ob


def set_tex(ob, img):
    ob.data.materials[0].node_tree.nodes["Image Texture"].image = img


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def make_icon(src, dst):
    img = bpy.data.images.load(src)
    s = img.size[0]
    px = np.array(img.pixels[:]).reshape(s, s, 4)
    k = s // ICON
    a = px[..., 3:4]
    small = (px[..., :3] * a).reshape(ICON, k, ICON, k, 3).mean((1, 3))
    alpha = a.reshape(ICON, k, ICON, k).mean((1, 3))
    rgb = np.where(alpha[..., None] > 0, small / np.maximum(alpha, 1e-6)[..., None], 0)
    solid = alpha > 0.35
    # contorno escuro de 1 px, como os icones vanilla
    grow = solid.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grow |= np.roll(solid, (dy, dx), (0, 1))
    out = np.zeros((ICON, ICON, 4))
    out[solid, :3], out[solid, 3] = rgb[solid], 1
    edge = grow & ~solid
    out[edge] = (0.12, 0.09, 0.07, 1)
    save_png(dst, out, ICON)
    bpy.data.images.remove(img)



# ---------- build / export / checar ----------
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = {name: make_obj(name, fn()) for name, fn in MESHES.items()}
    texs = {item: save_png(os.path.join(TEX_DIR, item + ".png"), make_atlas(pal), TEX) for item, _, pal in ITEMS}

    for name, ob in objs.items():
        t = tris(ob)
        print(f"[HS] {name}: {t} triangulos, dim {tuple(round(d, 3) for d in ob.dimensions)}")
        assert t <= MAX_TRIS, f"{name} passou de {MAX_TRIS} triangulos"
        set_tex(ob, texs[name if name in texs else next((i for i, m, _ in ITEMS if m == name), None)
                        or next(t for _, m, t, _ in HAND_MODELS if m == name)])
        for o in bpy.context.scene.objects:
            o.select_set(o is ob)
        # Exporta numa pasta temporaria e depois move: mesmo com path_mode="STRIP", o exportador grava o campo
        # Filename da textura como caminho absoluto da pasta de destino (expunha /Users/<usuario>/... no repo).
        tmp = tempfile.mkdtemp(prefix="hs_fbx_")
        bpy.ops.export_scene.fbx(filepath=os.path.join(tmp, name + ".fbx"), use_selection=True,
                                 object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", bake_space_transform=True,
                                 axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", path_mode="STRIP")
        dst = os.path.join(MESH_DIR, name + ".fbx")
        shutil.move(os.path.join(tmp, name + ".fbx"), dst)
        shutil.rmtree(tmp, ignore_errors=True)
        with open(dst, "rb") as f:
            assert os.path.expanduser("~").encode() not in f.read(), f"{dst} ainda tem caminho da pasta pessoal"

    for name in objs:  # reimporta e confere triangulos e UV
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(MESH_DIR, name + ".fbx"))
        imp = [o for o in bpy.data.objects if o not in before][0]
        assert tris(imp) == tris(objs[name]) and imp.data.uv_layers, name
        bpy.data.objects.remove(imp)
    print("[HS] reimport OK de", len(objs), "FBX")

    # ---------- HS_models.txt (gerado) ----------
    with open(os.path.join(MEDIA, "scripts/HS_models.txt"), "w") as fh:
        fh.write("""/*
  GERADO por art/blender/make_models.py. Nao editar a mao: rode o script de novo.
  Formato copiado do vanilla B42: vanilla-ref/scripts/generated/models_items.txt
  (Log, TreeBranch, CandleGround, HandTorch/HandTorchOn) e models_weapons.txt (Plank).
  Malhas em metros, Y para cima, frame identidade, como os .x vanilla (vanilla-ref/models).
  Uso nos itens: StaticModel = Homespun.<model>, WorldStaticModel = Homespun.<model>,
  Icone: Icon = <item> (arquivo media/textures/Item_<item>.png, 32x32).
*/
module Homespun
{
""")
        for item, mesh, _ in ITEMS:
            fh.write(f"    model {item}\n    {{\n        mesh = WorldItems/{mesh},\n"
                     f"        texture = WorldItems/{item},\n        scale = {SCALES.get(item, 1.0)},\n    }}\n\n")
        for item, (mesh, _, _, scale, _) in VANILLA.items():
            fh.write(f"    model {item}\n    {{\n        mesh = WorldItems/{mesh},\n"
                     f"        texture = WorldItems/{item},\n        scale = {scale},\n    }}\n\n")
        for model, mesh, tex, hscale in HAND_MODELS:
            fh.write(f"    model {model}\n    {{\n        mesh = WorldItems/{mesh},\n"
                     f"        texture = WorldItems/{tex},\n        scale = {hscale},\n")
            for bone, off, rot in HAND_ATTACH.get(model, [("Bip01_Prop2", *HAND_PROP2)]):
                fh.write(f"        attachment {bone}\n        {{\n            offset = {off},\n"
                         f"            rotate = {rot},\n        }}\n")
            fh.write("    }\n\n")
        fh.write("}\n")

    # ---------- renders e icones ----------
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "TEXTURE"
    sc.display.shading.show_cavity = True
    sc.world = bpy.data.worlds.new("w")
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    sc.collection.objects.link(cam)
    sc.camera = cam
    VIEW = Vector((1.0, -1.1, 1.0)).normalized()


    def shoot(show, path, res, pad=1.1):
        for o in sc.objects:
            if o.type == "MESH":
                o.hide_render = o not in show
        pts = [o.matrix_world @ v.co for o in show for v in o.data.vertices]
        c = sum(pts, Vector()) / len(pts)
        cam.location = c + VIEW * 5
        cam.rotation_euler = (-VIEW).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        loc = [inv @ p for p in pts]
        cam.data.ortho_scale = pad * max(max(p[k] for p in loc) - min(p[k] for p in loc) for k in (0, 1))
        xs, ys = [p.x for p in loc], [p.y for p in loc]
        cam.location = cam.matrix_world @ Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0))
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


    sc.render.film_transparent = True
    for item, mesh, _ in ITEMS:
        ob = objs[mesh]
        set_tex(ob, texs[item])
        tmp = os.path.join(RENDER_DIR, "_icon_tmp.png")
        shoot([ob], tmp, ICON * 4, pad=1.15)
        make_icon(tmp, os.path.join(ICON_DIR, f"Item_{item}.png"))
        sc.render.film_transparent = False
        shoot([ob], os.path.join(RENDER_DIR, item + ".png"), 400)
        sc.render.film_transparent = True
    for item, (_, _, png, _, color) in VANILLA.items():
        ob = import_vanilla(item)
        set_tex(ob, tint_png(os.path.join(VREF, png + ".png"), os.path.join(TEX_DIR, item + ".png"), color))
        tmp = os.path.join(RENDER_DIR, "_icon_tmp.png")
        shoot([ob], tmp, ICON * 4, pad=1.15)
        make_icon(tmp, os.path.join(ICON_DIR, f"Item_{item}.png"))
        sc.render.film_transparent = False
        shoot([ob], os.path.join(RENDER_DIR, item + ".png"), 400)
        sc.render.film_transparent = True
    os.remove(os.path.join(RENDER_DIR, "_icon_tmp.png"))

    # folha de contato com todos os icones ampliados 4x, para conferir
    sheet_items = [i for i, _, _ in ITEMS] + list(VANILLA)
    sheet_n = len(sheet_items)
    cols = 6
    rows = math.ceil(sheet_n / cols)
    S = ICON * 4
    sheet = np.full((rows * S, cols * S, 4), (0.25, 0.25, 0.25, 1.0))
    for i, item in enumerate(sheet_items):
        img = bpy.data.images.load(os.path.join(ICON_DIR, f"Item_{item}.png"))
        ic = np.array(img.pixels[:]).reshape(ICON, ICON, 4).repeat(4, 0).repeat(4, 1)
        r, c = rows - 1 - i // cols, i % cols
        blk = sheet[r * S:(r + 1) * S, c * S:(c + 1) * S]
        blk[:] = blk * (1 - ic[..., 3:4]) + ic * ic[..., 3:4]
        bpy.data.images.remove(img)
    sv = bpy.data.images.new("sheet", cols * S, rows * S, alpha=True)
    sv.pixels = sheet.ravel().tolist()
    sv.filepath_raw = os.path.join(RENDER_DIR, "icones_x4.png")
    sv.file_format = "PNG"
    sv.save()
    print("[HS] pronto")
