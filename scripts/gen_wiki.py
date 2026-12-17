#!/usr/bin/env python3
"""Gera as paginas da wiki do GitHub (receitas de cada item) a partir dos scripts do mod.

Uso: python3 scripts/gen_wiki.py <pasta-de-saida> [idioma]
     (rodar na raiz do repositorio; precisa de vanilla-ref/ para os nomes dos itens do jogo)
     idioma = nome de um arquivo em scripts/wiki_lang/ sem o .json (padrao: en)

A saida e o conteudo do repositorio da wiki (zomboid-homespun.wiki.git): Home.md, _Sidebar.md,
_Footer.md e uma pagina por item. Rodar de novo a cada versao e commitar na wiki.
Tudo que vem dos scripts e automatico. Nomes de itens, receitas, pericias e opcoes de sandbox vem das
traducoes do jogo e do mod (Translate/<pasta>); o resto do texto (notas, rotulos, frases) vem de
scripts/wiki_lang/<idioma>.json, com en.json como base para o que faltar.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MEDIA = os.path.join(ROOT, "mod", "42", "media")
VANILLA_TR = os.path.join(ROOT, "vanilla-ref", "lua", "shared", "Translate")
MOD_TR = os.path.join(MEDIA, "lua", "shared", "Translate")
LANG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wiki_lang")
RAW = "https://raw.githubusercontent.com/paulo2nd/zomboid-homespun/main"
REPO = "https://github.com/paulo2nd/zomboid-homespun"
WORKSHOP = "https://steamcommunity.com/sharedfiles/filedetails/?id=3850315912"


# ---------------------------------------------------------------- leitura

def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def strip_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def blocks(text, keyword):
    """Devolve {nome: corpo} para cada 'keyword Nome { ... }' no nivel em que aparecer."""
    out = {}
    for m in re.finditer(r"\b" + keyword + r"\s+(\w+)\s*\{", text):
        i, depth = m.end(), 1
        while depth:
            c = text[i]
            depth += (c == "{") - (c == "}")
            i += 1
        out[m.group(1)] = text[m.end():i - 1]
    return out


def sub_block(body, name):
    m = re.search(r"\b" + name + r"\s*\{", body)
    if not m:
        return None
    i, depth = m.end(), 1
    while depth:
        c = body[i]
        depth += (c == "{") - (c == "}")
        i += 1
    return body[m.end():i - 1]


def top_fields(body):
    """Campos 'Chave = valor,' fora de sub-blocos."""
    flat, depth = [], 0
    for c in body:
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif depth == 0:
            flat.append(c)
    fields = {}
    for line in "".join(flat).splitlines():
        m = re.match(r"\s*(\w+)\s*=\s*(.*?),?\s*$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def lines_of(block):
    return [l.strip().rstrip(",") for l in (block or "").splitlines() if l.strip()]


def parse_recipe(body):
    r = top_fields(body)
    r["mappers"] = {}
    for name, mbody in blocks(body, "itemMapper").items():
        r["mappers"][name] = list(dict.fromkeys(re.findall(r"^\s*([\w.]+)\s*=", mbody, re.M)))
    r["inputs"] = lines_of(sub_block(body, "inputs"))
    r["outputs"] = lines_of(sub_block(body, "outputs"))
    return r


# ---------------------------------------------------------------- nomes

# preenchidos por load_lang(); as funcoes abaixo leem daqui
L = {}           # textos da wiki no idioma escolhido (en.json + <idioma>.json por cima)
L_PAGES = {}     # titulos de pagina do proprio idioma, sem herdar do en.json
TR = {}          # traducoes do jogo/mod por arquivo: TR["ItemName"], TR["mod.Recipes"]...


def load_lang(code):
    en = load_json(os.path.join(LANG_DIR, "en.json"))
    own = load_json(os.path.join(LANG_DIR, code + ".json")) if code != "en" else en
    if not own:
        sys.exit("idioma sem arquivo: " + os.path.join(LANG_DIR, code + ".json"))
    L.clear()
    for k, v in en.items():
        L[k] = {**v, **own.get(k, {})} if isinstance(v, dict) else own.get(k, v)
    L_PAGES.clear()
    L_PAGES.update(own.get("pages", {}))
    # o que falta na pasta do idioma cai no EN
    folder = L["translate_dir"]
    TR.clear()
    for f in ("ItemName", "Recipes", "Tooltip", "IG_UI", "Fluids"):
        TR[f] = {**load_json(os.path.join(VANILLA_TR, "EN", f + ".json")), **load_json(os.path.join(VANILLA_TR, folder, f + ".json"))}
    for f in ("ItemName", "Recipes", "Tooltip", "Sandbox"):
        TR["mod." + f] = {**load_json(os.path.join(MOD_TR, "EN", f + ".json")), **load_json(os.path.join(MOD_TR, folder, f + ".json"))}


def T(key, **kw):
    """Texto da wiki pela chave em L["text"]; listas viram linhas. Campos {nome} preenchidos com kw."""
    v = L["text"][key]
    if isinstance(v, list):
        v = "\n".join(v)
    return v.format(**kw) if kw else v


def item_name(full):
    # aliases: nomes repetidos no jogo (o EN chama Base.Bowl e Base.ClayBowl de "Bowl")
    if full in L["aliases"]:
        return L["aliases"][full]
    if full == "*":
        return T("any_item")
    if "." not in full:
        full = "Base." + full
    name = TR["mod.ItemName"].get(full) or TR["ItemName"].get(full)
    if name:
        return name
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", full.split(".", 1)[1]).replace("_", " ")


def recipe_name(rid):
    return TR["mod.Recipes"].get(rid) or TR["Recipes"].get(rid) or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", rid).replace("_", " ")


def build_name(rid):
    """Nome da construcao/receita vanilla, com o nivel quando o id tem LvlN (o EN repete o nome nos tres niveis)."""
    name = recipe_name(rid)
    m = re.search(r"Lvl(\d)", rid)
    if m:
        name = re.sub(r"\s*Lvl\s*\d", "", name) + T("build_level", n=m.group(1))
    return name


def tooltip(key):
    return TR["mod.Tooltip"].get(key) or TR["Tooltip"].get(key, "").replace("<br>", " ")


# ---------------------------------------------------------------- dados do mod

SCRIPTS = os.path.join(MEDIA, "scripts")
RECIPES = {k: parse_recipe(v) for k, v in blocks(strip_comments(read(os.path.join(SCRIPTS, "HS_recipes.txt"))), "craftRecipe").items()}
ITEMS_RAW = blocks(strip_comments(read(os.path.join(SCRIPTS, "HS_items.txt"))), "item")
ITEMS = {}
for _k, _v in ITEMS_RAW.items():
    ITEMS[_k] = top_fields(_v)
    fc = sub_block(_v, "FluidContainer")
    if fc:
        ITEMS[_k]["_capacity"] = top_fields(fc).get("Capacity")
ENTITIES = {}
for _k, _v in blocks(strip_comments(read(os.path.join(SCRIPTS, "HS_entities.txt"))), "entity").items():
    cr = sub_block(_v, "CraftRecipe")
    fc = top_fields(sub_block(_v, "FluidContainer") or "")
    ENTITIES[_k] = {"recipe": parse_recipe(cr), "fluid": fc}
EVOLVED = {k: top_fields(v) for k, v in blocks(strip_comments(read(os.path.join(SCRIPTS, "HS_evolvedrecipes.txt"))), "evolvedrecipe").items()}

# revistas que ensinam receitas do mod
MAGAZINES = {}
_over = read(os.path.join(MEDIA, "lua", "shared", "HS_ItemOverrides.lua"))
_learned = re.search(r"local LEARNED = \{(.*?)\n\}", _over, re.S).group(1)
for _mag, _ids in re.findall(r'\["(Base\.\w+)"\] = \{(.*?)\}', _learned, re.S):
    for rid in re.findall(r'"(HS_\w+)"', _ids):
        MAGAZINES.setdefault(rid, []).append(_mag)

# receitas e construcoes vanilla que aceitam itens do Homespun (HS_NailRecipes.lua, gerado por gen_pegs.py)
VANILLA_SUBS = []  # (tipo, id, nivel carpintaria, qtd, item vanilla, item HS, regra)
_nail = read(os.path.join(MEDIA, "lua", "shared", "HS_NailRecipes.lua"))
_section = None
for line in _nail.splitlines():
    if line.startswith("local RECIPES"):
        _section = "recipe"
    elif line.startswith("local ENTITIES"):
        _section = "build"
    m = re.match(r"^    (\w+) = \{ (\d+), (.*)$", line)
    if m and _section:
        for s in re.findall(r'\{(\d+), (\d+), "([^"]+)", "([^"]+)", "(\w+)"', m.group(3)):
            VANILLA_SUBS.append((_section, m.group(1), int(m.group(2)), int(s[1]), s[2], s[3], s[4]))

SANDBOX_DEFAULTS = {}
for m in re.finditer(r"option Homespun\.(\w+)\s*\{(.*?)\}", read(os.path.join(MEDIA, "sandbox-options.txt")), re.S):
    f = dict(re.findall(r"(\w+)\s*=\s*([^,\n]+)", m.group(2)))
    SANDBOX_DEFAULTS[m.group(1)] = f

# opcoes de sandbox que mexem em cada receita (HS_Sandbox.lua / HS_NailRecipes.lua / OnAddToMenu)
RECIPE_SANDBOX = {
    "HS_MakeWoodenPeg": ["PegsPerBranch", "PegCarveTime"],
    "HS_MakeWoodenPegsFromPlank": ["PegsPerBranch", "PegCarveTime"],
    "HS_RenderTallow": ["FatPerTallow"],
    "HS_SplitLogWedge": ["PlanksPerLog"],
    "HS_CarveWoodenWedge": ["WedgeCarvingLevel"],
    "HS_FixWithHideGlue": ["GluePerRepair"],
    "HS_MakeTreatedTwine": ["TreatedTwine"],
    "HS_MakeFishingNetTwine": ["TreatedTwine", "RecipesNeedLearning"],
    "HS_MakeConfitJar": ["RecipesNeedLearning"],
    "HS_CarveWoodenLever": ["WoodenLever", "WoodenLeverCarvingLevel"],
    "HS_CarveBoneBuckle": ["BoneBuckle"],
    "HS_CarveWoodenGambrel": ["WoodenGambrel"],
}
ITEM_SANDBOX = {
    "HS_TallowTorch": ["TorchDuration"],
    "HS_StoneHoe": ["StoneHoeDurability"],
    "HS_WoodenJacks": ["WoodenJacksDurability"],
    "HS_AnimalFat": ["FatMultiplier"],
    "HS_WoodenPeg": ["PegMaxWoodwork"],
    "HS_LeatherHinge": ["DoorPartsLvl1", "DoorPartsAllLevels"],
    "HS_WoodenHandle": ["DoorPartsLvl1", "DoorPartsAllLevels"],
}

# gordura no abate (HS_AnimalFat.lua)
FAT_TABLE = re.findall(r'\{ "(\w+)", (\d+), (\d+) \}', read(os.path.join(MEDIA, "lua", "shared", "HS_AnimalFat.lua")))



# ---------------------------------------------------------------- paginas

# secoes = categorias do menu de crafting (as mesmas das imagens _steam_<Categoria>.png e da descricao da Workshop),
# mais o menu de construcao e as receitas novas de itens do jogo. Cada pagina fica na categoria do seu item principal.
# (chave da secao, [(pagina, itens HS, receitas extra que produzem item vanilla)]).
# Titulos de secao e de pagina vem do idioma (L["sections"], L["pages"]); sem titulo, a pagina usa o nome do item principal.
PAGES = [
    ("Carving", [
        ("Wooden-Peg", ["HS_WoodenPeg"], []),
        ("Wooden-Wedge", ["HS_WoodenWedge"], []),
        ("Wooden-Door-Pull", ["HS_WoodenHandle"], []),
        ("Wooden-Lever", ["HS_WoodenLever"], []),
        ("Wooden-Gambrel", ["HS_WoodenGambrel"], []),
        ("Wooden-Glass-Jacks", ["HS_WoodenJacks"], []),
        ("Reinforced-Wooden-Tongs", ["HS_ReinforcedWoodenTongs"], []),
        ("Tallow-Sealed-Lid", ["HS_SealedLid"], []),
        ("Bone-Shears", ["HS_BoneShears"], []),
        ("Bone-Buckle", ["HS_BoneBuckle"], []),
    ]),
    ("Carpentry", [
        ("Rough-Plank", ["HS_RoughPlank"], ["HS_CarveRoughPlank"]),
        ("Leather-Hinge", ["HS_LeatherHinge"], []),
    ]),
    ("Assembly", [
        ("Sharpened-Bone-Comb", ["HS_BoneShearingCombHead", "HS_BoneShearingComb"], []),
    ]),
    ("Knapping", [
        ("Stone-Hoe", ["HS_StoneHoe"], []),
    ]),
    ("Pottery", [
        ("Clay-Cooking-Pot", ["HS_ClayCookingPotUnfired", "HS_ClayCookingPot", "HS_ClayPotSoup", "HS_ClayPotStew"], ["HS_ServeClayPot"]),
        ("Clay-Frying-Pan", ["HS_ClayFryingPanUnfired", "HS_ClayFryingPan", "HS_ClayPanFriedVegetables"], []),
        ("Clay-Baking-Tray", ["HS_ClayBakingTrayUnfired", "HS_ClayBakingTray", "HS_ClayCookiesChocolateDough",
                                                             "HS_ClayCookieChocolateChipDough", "HS_ClayCookiesOatmealDough",
                                                             "HS_ClayCookiesSugarDough", "HS_ClayCookiesShortbreadDough"], []),
        ("Clay-Oil-Lamp", ["HS_ClayOilLampUnfired", "HS_ClayOilLamp", "HS_ClayOilLampLit"], []),
    ]),
    ("Cooking", [
        ("Animal-Fat", ["HS_AnimalFat"], []),
        ("Tallow", ["HS_Tallow"], []),
        ("Hide-Glue", ["HS_HideGlue"], []),
        ("Jar-of-Vegetables-in-Fat", ["HS_ConfitJar", "HS_ConfitJar_Open"], []),
    ]),
    ("Fire", [
        ("Improvised-Torch", ["HS_TallowTorch", "HS_TallowTorchLit"], []),
        ("Tallow-Candle", ["HS_TallowCandle", "HS_TallowCandleLit"], []),
    ]),
    ("Tailoring", [
        ("Tallow-Treated-Twine", ["HS_TreatedTwine"], []),
        ("Leather-Canteen", ["HS_LeatherCanteen"], []),
    ]),
    ("Building", [
        ("Leather-Rain-Collector", [], ["entity:HS_RainCollector_Leather"]),
    ]),
    ("NewRecipes", [
        ("Stone-Mace-Head", [], ["HS_MakeStoneMaceHead"]),
        ("Fishing-Net", [], ["HS_MakeFishingNetTwine"]),
        ("Wire", [], ["HS_DrawWire"]),
        ("Rake-Head", [], ["HS_ForgeRakeHead"]),
    ]),
]

PAGE_OF = {}
for _sec, _pages in PAGES:
    for _slug, _items, _extra in _pages:
        for _it in _items:
            PAGE_OF["Homespun." + _it] = _slug


def main_item(items):
    """Item principal da pagina: o "pronto" (sem Unfired/Lit/Open/comida)."""
    for it in items:
        if not re.search(r"Unfired|Lit$|_Open$|Soup|Stew|Fried|Dough|Head$", it):
            return it
    return None


def page_title(slug):
    items = next(i for _s, pages in PAGES for p, i, _e in pages if p == slug)
    main = main_item(items)
    return L_PAGES.get(slug) or (item_name("Homespun." + main) if main else L["pages"][slug])

# ---------------------------------------------------------------- formatacao

def icon_md(item_id, size=32):
    it = ITEMS.get(item_id, {})
    icon = it.get("Icon", item_id)
    path = os.path.join(MEDIA, "textures", "Item_" + icon + ".png")
    if not os.path.exists(path):
        return ""
    return '<img src="%s/mod/42/media/textures/Item_%s.png" width="%d" alt="">' % (RAW, icon, size)


def link_item(full):
    if not full.startswith(("Base.", "Homespun.")) and full != "*":
        full = "Base." + full
    name = item_name(full)
    page = PAGE_OF.get(full)
    if page:
        return "[%s](%s)" % (name, page)
    return name


def parse_input(line):
    """Devolve dict: kind (item/tag/fluid/any), qty, names (lista de textos), mode, flags."""
    if line.startswith("-fluid"):
        m = re.match(r"-fluid ([\d.]+) (?:categories)?\[([^\]]*)\]", line)
        return {"kind": "fluid", "qty": m.group(1), "what": m.group(2)}
    m = re.match(r"item (\d+) (tags\[[^\]]*\]|\[[^\]]*\]|\S+)(.*)$", line)
    qty, what, rest = int(m.group(1)), m.group(2), m.group(3)
    mode = re.search(r"mode:(\w+)", rest)
    flags = re.search(r"flags\[([^\]]*)\]", rest)
    d = {"qty": qty, "mode": mode.group(1) if mode else "destroy", "flags": flags.group(1).split(";") if flags else [], "raw": line}
    if what.startswith("tags["):
        d["kind"] = "tag"
        d["names"] = [L["tags"].get(t, t) for t in what[5:-1].split(";")]
    elif what == "[*]":
        d["kind"] = "any"
    else:
        d["kind"] = "item"
        names = []
        for part in what.strip("[]").split(";"):
            n = None
            if ":" in part and part.split(":")[0].isdigit():
                n, part = part.split(":", 1)
            txt = link_item(part)
            if n:
                txt += " (%s)" % n
            names.append(txt)
        d["names"] = names
        d["ids"] = [p.split(":")[-1] for p in what.strip("[]").split(";")]
    return d


def fmt_names(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + T("or") + names[-1]


def flag_note(flags):
    notes = [L["flags"][f] for f in flags if f in L["flags"]]
    return " (%s)" % ", ".join(notes) if notes else ""


def recipe_rows(r):
    """Devolve (consumidos, ferramentas) como listas de texto."""
    ins = [parse_input(l) for l in r["inputs"]]
    used, tools = [], []
    water = [i for i in ins if i["kind"] == "fluid"]
    for i in ins:
        if i["kind"] == "fluid":
            continue
        if i["kind"] == "any":
            if water:
                w = water.pop(0)
                used.append(T("water_any", qty=w["qty"]))
            else:
                used.append(T("any_fits", qty=i["qty"]))
            continue
        text = "%d × %s%s" % (i["qty"], fmt_names(i["names"]), flag_note(i["flags"]))
        if i["qty"] == 1 and i["mode"] == "keep":
            text = "%s%s" % (fmt_names(i["names"])[0].upper() + fmt_names(i["names"])[1:], flag_note(i["flags"]))
        (tools if i["mode"] == "keep" else used).append(text)
    for w in water:
        fluid = TR["Fluids"].get("Fluid_Name_" + w["what"], w["what"])
        used.append(T("fluid", qty=w["qty"], fluid=fluid.lower()))
    return used, tools


def outputs_text(r):
    outs = []
    for l in r["outputs"]:
        m = re.match(r"item (\d+) (\S+)", l)
        if not m:
            continue
        qty, what = m.group(1), m.group(2)
        if what.startswith("mapper:"):
            keys = r["mappers"].get(what[7:], [])
            txt = fmt_names([link_item(k) for k in keys]) if keys else T("out_matching")
            if len(keys) > 1:
                txt += T("out_matches_input")
            elif keys and ("Pot" in keys[0] or "Tray" in keys[0] or "Pan" in keys[0]):
                txt += T("out_empty_back")
            outs.append("%s × %s" % (qty, txt))
        else:
            flags = re.search(r"flags\[([^\]]*)\]", l)
            extra = ""
            if flags and "HasNoUses" in flags.group(1):
                extra = T("out_empty")
            if flags and "EquipSecondary" in flags.group(1):
                extra = T("out_equipped")
            outs.append("%s × %s%s" % (qty, link_item(what), extra))
    return outs


def skill_text(value):
    out = []
    for part in value.split(";"):
        s, n = part.split(":")
        out.append("%s %s" % (TR["IG_UI"].get("IGUI_perks_" + s, s), n))
    return ", ".join(out)


def station_text(r):
    tags = r.get("Tags", r.get("tags", "")).split(";")
    main = [L["stations"][t] for t in tags if t in L["stations"]]
    if not main and "Carpentry" in tags:
        main = [T("station_building")]
    extra = [L["extra_tags"][t] for t in tags if t in L["extra_tags"]]
    txt = ", ".join(main) or "-"
    if extra:
        txt += " (" + ", ".join(extra) + ")"
    if r.get("OnTest") == "RecipeCodeOnTest.openFire":
        txt += T("needs_open_fire")
    return txt


def sandbox_name(key):
    return TR["mod.Sandbox"].get("Sandbox_Homespun_" + key, key)


def sandbox_default(key):
    d = SANDBOX_DEFAULTS.get(key, {}).get("default", "?").strip()
    return {"true": T("on"), "false": T("off")}.get(d, d)


def sandbox_list(keys):
    return "<br>".join(T("sandbox_default", name=sandbox_name(k), default=sandbox_default(k)) for k in keys)


def recipe_md(rid, r, title=None):
    md = ["### %s" % (title or recipe_name(rid)), ""]
    used, tools = recipe_rows(r)
    rows = []
    if used:
        rows.append((T("lbl_ingredients"), "<br>".join(used)))
    if tools:
        rows.append((T("lbl_tools"), "<br>".join(tools)))
    rows.append((T("lbl_where"), station_text(r)))
    if r.get("SkillRequired"):
        rows.append((T("lbl_skill"), skill_text(r["SkillRequired"])))
    rows.append((T("lbl_time"), r.get("time", "50")))
    if r.get("xpAward"):
        rows.append((T("lbl_xp"), skill_text(r["xpAward"])))
    learn = []
    if r.get("NeedToBeLearn") == "true":
        if MAGAZINES.get(rid):
            learn.append(T("learn_read", what=T("or").join(item_name(m) for m in MAGAZINES[rid])))
        if r.get("AutoLearnAny"):
            learn.append(T("learn_reach", what=skill_text(r["AutoLearnAny"])))
        rows.append((T("lbl_learned"), "; ".join(learn) or T("yes")))
    outs = outputs_text(r)
    if outs:
        rows.append((T("lbl_result"), "<br>".join(outs)))
    if r.get("Tooltip") and r["Tooltip"] != "Tooltip_Recipe_OpenFire" and tooltip(r["Tooltip"]):
        rows.append((T("lbl_note"), tooltip(r["Tooltip"])))
    sb = RECIPE_SANDBOX.get(rid, [])
    if sb:
        rows.append((T("lbl_sandbox"), sandbox_list(sb)))
    md.append("| | |")
    md.append("|---|---|")
    for k, v in rows:
        md.append("| **%s** | %s |" % (k, v))
    md.append("")
    return md


def item_stats(item_id):
    it = ITEMS[item_id]
    rows = []
    if it.get("Weight"):
        rows.append((T("lbl_weight"), it["Weight"]))
    if it.get("ConditionMax"):
        rows.append((T("lbl_durability"), it["ConditionMax"]))
    if it.get("_capacity"):
        rows.append((T("lbl_capacity"), it["_capacity"] + " L"))
    if it.get("LightDistance"):
        rows.append((T("lbl_light"), it["LightDistance"]))
    if it.get("MinDamage"):
        rows.append((T("lbl_damage"), T("range", lo=it["MinDamage"], hi=it["MaxDamage"])))
    if it.get("DaysFresh"):
        rows.append((T("lbl_fresh"), T("days", fresh=it["DaysFresh"], rotten=it["DaysTotallyRotten"])))
    if it.get("Calories"):
        rows.append((T("lbl_calories"), it["Calories"]))
    tags = [L["item_tags"][t] for t in it.get("Tags", "").split(";") if t in L["item_tags"]]
    if tags:
        rows.append((T("lbl_works_as"), "<br>".join(tags)))
    return rows


def recipes_producing(full):
    out = []
    for rid, r in RECIPES.items():
        for l in r["outputs"]:
            if re.match(r"item \d+ " + re.escape(full) + r"\b", l):
                out.append(rid)
                break
    return out


def recipes_using(full):
    out = []
    for rid, r in RECIPES.items():
        if any(re.search(r"[\[;:]" + re.escape(full) + r"[\];]", l) for l in r["inputs"]):
            out.append(rid)
    for eid, e in ENTITIES.items():
        if any(re.search(r"[\[;]" + re.escape(full) + r"[\];]", l) for l in e["recipe"]["inputs"]):
            out.append("entity:" + eid)
    return out


def subs_for(full):
    return [s for s in VANILLA_SUBS if s[5] == full]


RULE_TEXT = {
    "peg": lambda lvl: T("rule_always") if lvl <= 3 else T("rule_peg", name=sandbox_name("PegMaxWoodwork"), lvl=lvl),
    "door1": lambda lvl: T("rule_on", name=sandbox_name("DoorPartsLvl1")),
    "doorX": lambda lvl: T("rule_off", name=sandbox_name("DoorPartsAllLevels")),
    "buckle": lambda lvl: T("rule_on", name=sandbox_name("BoneBuckle")),
    "gambrel": lambda lvl: T("rule_on", name=sandbox_name("WoodenGambrel")),
}


def subs_table(subs, sort_key):
    carp = any(s[6] != "buckle" for s in subs)
    md = ["| %s | %s |%s %s |" % (T("col_recipe"), T("col_replaces"), (" %s |" % T("col_carpentry")) if carp else "", T("col_accepted")),
          "|---|---|%s---|" % ("---|" if carp else "")]
    for kind, rid, lvl, qty, van, hs, rule in sorted(subs, key=sort_key):
        md.append("| %s%s | %d × %s |%s %s |" % (build_name(rid), T("build_suffix") if kind == "build" else "", qty, item_name(van),
                                                 (" %s |" % (lvl or "-")) if carp else "", RULE_TEXT[rule](lvl)))
    md.append("")
    return md


def vanilla_subs_md(full, compact=False):
    subs = subs_for(full)
    if not subs:
        return []
    md = ["## " + T("h_vanilla_accept"), ""]
    if compact:
        on = [s for s in subs if s[6] != "peg" or s[2] <= 3]
        md.append(T("subs_compact", on=len(on), total=len(subs), anchor=anchor(item_name(full))))
        md.append("")
        return md
    return md + subs_table(subs, lambda s: (s[2], s[0], build_name(s[1])))


def anchor(text):
    # mesma regra do GitHub: minusculas, tira pontuacao (letras acentuadas ficam), espaco vira hifen
    return re.sub(r"[^\w -]", "", text.lower()).replace(" ", "-")


def used_in_md(item_ids):
    rows = []
    for item_id in item_ids:
        full = "Homespun." + item_id
        for rid in recipes_using(full):
            if rid.startswith("entity:"):
                name = recipe_name(rid[7:])
                target = PAGE_FOR_RECIPE.get(rid)
            else:
                name = recipe_name(rid)
                target = PAGE_FOR_RECIPE.get(rid)
            if target and target == CURRENT_PAGE[0]:
                continue
            rows.append("- [%s](%s)" % (name, target) if target else "- " + name)
        for evo in EVOLVED.values():
            if evo.get("BaseItem") == full and PAGE_OF.get(evo.get("ResultItem")) != CURRENT_PAGE[0]:
                rows.append("- " + T("used_in_evolved", name=evo_name(evo), max=evo.get("MaxItems")))
    rows = list(dict.fromkeys(rows))
    if not rows:
        return []
    return ["## " + T("h_used_in"), ""] + rows + [""]


def evo_name(evo):
    # o jogo traduz receitas evolutivas pela chave do Name sem espacos (Recipes.json: "PrepareSoup")
    return recipe_name(evo["Name"].replace(" ", "")) if evo["Name"].replace(" ", "") in {**TR["Recipes"], **TR["mod.Recipes"]} else evo["Name"]


# receita -> pagina em que ela aparece
PAGE_FOR_RECIPE = {}
CURRENT_PAGE = [None]


def page_recipes(items, extra):
    rids = []
    for item_id in items:
        for rid in recipes_producing("Homespun." + item_id):
            if rid not in rids:
                rids.append(rid)
    order = list(RECIPES)
    rids.sort(key=order.index)
    for e in extra:
        if e not in rids:
            rids.append(e)
    # receitas que so consomem itens da pagina e nao geram item (conserto, servir)
    for item_id in items:
        for rid in recipes_using("Homespun." + item_id):
            r = RECIPES.get(rid)
            if r and rid not in rids and not any(re.search(r"Homespun\.", o) for o in r["outputs"]) and not r["outputs"]:
                rids.append(rid)
    return rids


for _sec, _pages in PAGES:
    for _slug, _items, _extra in _pages:
        for _rid in page_recipes(_items, _extra):
            PAGE_FOR_RECIPE.setdefault(_rid, _slug)

def item_page(slug, items, extra):
    CURRENT_PAGE[0] = slug
    main = main_item(items) or (items[-1] if items else None)
    md = []
    head_icon = icon_md(main, 64) if main else (icon_md("HS_RainCollectorLeather", 64) if slug == "Leather-Rain-Collector" else "")
    if head_icon:
        md += [head_icon, ""]
    md += [L["notes"].get(slug, ""), ""]
    if main:
        tip = TR["mod.Tooltip"].get(ITEMS[main].get("Tooltip", ""), "")
        if tip:
            md += [T("in_game", tip=tip), ""]

    # como conseguir
    md += ["## " + T("h_how_to_get"), ""]
    if "HS_AnimalFat" in items:
        md += [T("fat_intro"), "", "| %s | %s |" % (T("col_animal"), T("col_fat")), "|---|---|"]
        for name, lo, hi in FAT_TABLE:
            md.append("| %s | %s |" % (L["animals"].get(name, name), lo if lo == hi else T("range", lo=lo, hi=hi)))
        md += ["", T("fat_none"), ""]
    for rid in page_recipes(items, extra):
        if rid.startswith("entity:"):
            e = ENTITIES[rid[7:]]
            md += recipe_md(rid[7:], e["recipe"], recipe_name(rid[7:]))
            continue
        md += recipe_md(rid, RECIPES[rid])
    for item_id in items:
        for evo_id, evo in EVOLVED.items():
            if evo.get("ResultItem") == "Homespun." + item_id:
                md += ["### %s (%s)" % (evo_name(evo), item_name("Homespun." + item_id)), "",
                       T("evolved_water", base=item_name(evo["BaseItem"]), water=evo.get("MinimumWater", "0"), max=evo.get("MaxItems"))
                       if evo.get("MinimumWater") else
                       T("evolved", max=evo.get("MaxItems"), base=item_name(evo["BaseItem"])), ""]
    if items and any(i in ("HS_TallowTorch", "HS_ClayOilLamp") for i in items):
        md += ["### " + T("h_friction"), "", T("friction"), ""]
    if "HS_BoneShearingComb" in items:
        md += ["### " + T("h_using_it"), "", T("comb_using"), ""]

    # stats
    for item_id in items:
        rows = item_stats(item_id)
        if not rows:
            continue
        md += [("## %s %s" % (icon_md(item_id, 24), item_name("Homespun." + item_id))).replace("##  ", "## ")
               if len(items) > 1 else "## " + T("h_stats"), ""]
        md += ["| | |", "|---|---|"] + ["| **%s** | %s |" % r for r in rows]
        sb = ITEM_SANDBOX.get(item_id, [])
        if sb:
            md.append("| **%s** | %s |" % (T("lbl_sandbox"), sandbox_list(sb)))
        md.append("")
    if slug == "Leather-Rain-Collector":
        e = ENTITIES["HS_RainCollector_Leather"]
        md += ["## " + T("h_stats"), "", "| | |", "|---|---|", "| **%s** | %s L |" % (T("lbl_capacity"), e["fluid"].get("Capacity")), ""]

    md += used_in_md(items)
    for item_id in items:
        md += vanilla_subs_md("Homespun." + item_id, compact=(item_id == "HS_WoodenPeg"))
    return "\n".join(md).rstrip() + "\n"


def subs_page():
    md = [T("subs_intro"), ""]
    by_item = {}
    for s in VANILLA_SUBS:
        by_item.setdefault(s[5], []).append(s)
    for full in ["Homespun.HS_WoodenPeg", "Homespun.HS_LeatherHinge", "Homespun.HS_WoodenHandle",
                 "Homespun.HS_BoneBuckle", "Homespun.HS_WoodenGambrel"]:
        subs = by_item.get(full, [])
        md += ["## %s" % item_name(full), "", T("subs_page", link=link_item(full)), ""]
        if full == "Homespun.HS_WoodenPeg":
            md += [T("subs_peg", name=sandbox_name("PegMaxWoodwork"), default=sandbox_default("PegMaxWoodwork")), ""]
        md += subs_table(subs, lambda s: (s[2], s[0], build_name(s[1])))
    md += ["## " + T("h_magazines"), "", T("magazines_intro"), ""]
    by_mag = {}
    for rid, mags in MAGAZINES.items():
        for mag in mags:
            by_mag.setdefault(item_name(mag), []).append(rid)
    for mag, rids in sorted(by_mag.items()):
        links = []
        for rid in rids:
            page = PAGE_FOR_RECIPE.get(rid)
            links.append("[%s](%s)" % (recipe_name(rid), page) if page else recipe_name(rid))
        md.append("- **%s**: %s" % (mag, ", ".join(links)))
    md.append("")
    return "\n".join(md)


def sandbox_page():
    md = [T("sandbox_intro"), "",
          "| %s | %s | %s | %s |" % (T("col_option"), T("col_default"), T("col_range"), T("col_what")), "|---|---|---|---|"]
    for key, f in SANDBOX_DEFAULTS.items():
        rng = T("range", lo=f["min"].strip(), hi=f["max"].strip()) if "min" in f else T("on_off")
        md.append("| %s | %s | %s | %s |" % (sandbox_name(key), sandbox_default(key), rng,
                                            TR["mod.Sandbox"].get("Sandbox_Homespun_%s_tooltip" % key, "")))
    md.append("")
    return "\n".join(md)


def home_page(version):
    md = ['<img src="%s/workshop/images/banner_hero.png" alt="Homespun: Pre-Industrial Survival">' % RAW, "",
          T("home_intro", version=version), "",
          T("home_about"), "",
          T("home_links", workshop=WORKSHOP, repo=REPO), ""]
    for sec, pages in PAGES:
        md += ["## " + L["sections"][sec], "", "| | %s | %s |" % (T("col_item"), T("col_how")), "|---|---|---|"]
        for slug, items, extra in pages:
            main = main_item(items)
            ic = icon_md(main) if main else (icon_md("HS_RainCollectorLeather") if slug == "Leather-Rain-Collector" else "")
            how = summary(items, extra)
            md.append("| %s | [%s](%s) | %s |" % (ic, page_title(slug), slug, how))
        md.append("")
    md += ["## " + T("h_more"), "", T("home_more"), ""]
    return "\n".join(md)


def page_level(items, extra):
    """Nivel de pericia da receita que a Home resume (a primeira da pagina); 0 se nao pede pericia."""
    if "HS_AnimalFat" in items:
        return 0
    rid = page_recipes(items, extra)[0]
    r = ENTITIES[rid[7:]]["recipe"] if rid.startswith("entity:") else RECIPES[rid]
    return max((int(p.split(":")[1]) for p in r.get("SkillRequired", "").split(";") if ":" in p), default=0)


def summary(items, extra):
    if "HS_AnimalFat" in items:
        return T("sum_butcher")
    rids = page_recipes(items, extra)
    rid = rids[0]
    r = ENTITIES[rid[7:]]["recipe"] if rid.startswith("entity:") else RECIPES[rid]
    where = station_text(r).split(";")[0].split(" (")[0]
    sk = skill_text(r["SkillRequired"]) if r.get("SkillRequired") else ""
    fire = T("sum_fire") if r.get("OnTest") == "RecipeCodeOnTest.openFire" else ""
    kiln = T("sum_kiln") if any(RECIPES.get(x, {}).get("Tags", "").startswith("Kiln") for x in rids) else ""
    return "%s%s%s%s" % (where, fire, kiln, (" · " + sk) if sk else "")


def main():
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        sys.exit(1)
    out = sys.argv[1]
    load_lang(sys.argv[2] if len(sys.argv) == 3 else "en")
    os.makedirs(out, exist_ok=True)
    m = re.search(r"^## \[?v?([\d.]+)", read(os.path.join(ROOT, "CHANGELOG.md")), re.M)
    version = m.group(1) if m else "?"

    # dentro de cada secao: nivel de pericia crescente, depois nome
    PAGES[:] = [(sec, sorted(pages, key=lambda p: (page_level(p[1], p[2]), page_title(p[0])))) for sec, pages in PAGES]
    covered = set()
    files = {}
    for sec, pages in PAGES:
        for slug, items, extra in pages:
            covered.update(items)
            files[slug] = item_page(slug, items, extra)
    missing = set(ITEMS) - covered
    if missing:
        sys.exit("itens sem pagina: " + ", ".join(sorted(missing)))
    missing_r = set(RECIPES) - set(PAGE_FOR_RECIPE)
    if missing_r:
        sys.exit("receitas sem pagina: " + ", ".join(sorted(missing_r)))

    files["Home"] = home_page(version)
    files["Vanilla-Recipes-Accepting-Homespun-Items"] = subs_page()
    files["Sandbox-Options"] = sandbox_page()
    files["How-To-Read-Recipes"] = T("howto")
    side = [T("side_lang"), "", "**[%s](Home)**" % T("home"), ""]
    for sec, pages in PAGES:
        side += ["**%s**" % L["sections"][sec], ""] + ["- [%s](%s)" % (page_title(s), s) for s, i, e in pages] + [""]
    side += ["**%s**" % T("h_more"), "", T("side_more"), ""]
    files["_Sidebar"] = "\n".join(side)
    files["_Footer"] = T("footer", version=version, workshop=WORKSHOP, repo=REPO) + "\n"
    # links internos e nomes de arquivo levam o sufixo do idioma (vazio no EN).
    # _Sidebar e _Footer valem para a wiki inteira (o GitHub so aceita um de cada), entao so o EN os escreve.
    suffix = L["slug_suffix"]
    slugs = {k for k in files if not k.startswith("_")}

    def relink(m):
        return "](%s%s%s)" % (m.group(1), suffix, m.group(2) or "") if m.group(1) in slugs else m.group(0)
    for name, text in files.items():
        if name.startswith("_"):
            if suffix:
                continue
        else:
            text = re.sub(r"\]\(([\w-]+)(#[^)]*)?\)", relink, text) if suffix else text
            # link para a mesma pagina no outro idioma; entra depois do relink porque aponta para fora deste idioma
            text = T("page_lang", slug=name) + "\n\n" + text
        with open(os.path.join(out, name + suffix + ".md"), "w", encoding="utf-8") as f:
            f.write(text)
    print("%d paginas em %s (versao %s)" % (len(files), out, version))


if __name__ == "__main__":
    main()
