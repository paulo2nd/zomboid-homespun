#!/usr/bin/env python3
"""Gera as paginas da wiki do GitHub (receitas de cada item) a partir dos scripts do mod.

Uso: python3 scripts/gen_wiki.py <pasta-de-saida>
     (rodar na raiz do repositorio; precisa de vanilla-ref/ para os nomes dos itens do jogo)

A saida e o conteudo do repositorio da wiki (zomboid-homespun.wiki.git): Home.md, _Sidebar.md,
_Footer.md e uma pagina por item. Rodar de novo a cada versao e commitar na wiki.
Tudo que vem dos scripts e automatico; o texto de cada pagina (NOTES) e as tabelas de nomes ficam aqui.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MEDIA = os.path.join(ROOT, "mod", "42", "media")
VANILLA_EN = os.path.join(ROOT, "vanilla-ref", "lua", "shared", "Translate", "EN")
MOD_EN = os.path.join(MEDIA, "lua", "shared", "Translate", "EN")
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

VANILLA_NAMES = load_json(os.path.join(VANILLA_EN, "ItemName.json"))
VANILLA_RECIPES = load_json(os.path.join(VANILLA_EN, "Recipes.json"))
VANILLA_TOOLTIPS = load_json(os.path.join(VANILLA_EN, "Tooltip.json"))
MOD_NAMES = load_json(os.path.join(MOD_EN, "ItemName.json"))
MOD_RECIPES = load_json(os.path.join(MOD_EN, "Recipes.json"))
MOD_TOOLTIPS = load_json(os.path.join(MOD_EN, "Tooltip.json"))
SANDBOX_EN = load_json(os.path.join(MOD_EN, "Sandbox.json"))

SKILLS = {
    "Carving": "Carving", "Woodwork": "Carpentry", "FlintKnapping": "Knapping", "Maintenance": "Maintenance",
    "Masonry": "Masonry", "Tailoring": "Tailoring", "Blacksmith": "Blacksmithing", "Pottery": "Pottery",
    "Cooking": "Cooking", "Fishing": "Fishing", "Husbandry": "Animal Care",
}

# tags de ferramenta/material pedidas nas receitas
TAGS = {
    "base:sharpknife": "sharp knife (any knife, or a sharp stone flake)",
    "base:meatcleaver": "meat cleaver",
    "base:dullknife": "butter knife",
    "base:stonemaul": "stone maul",
    "base:sledgehammer": "sledgehammer",
    "base:clubhammer": "club hammer",
    "base:hammer": "hammer",
    "base:hammerstone": "hammer stone",
    "base:mallet": "mallet",
    "base:knappingtool": "knapping tool",
    "base:crudechisel": "crude chisel",
    "base:masonschisel": "mason's chisel",
    "base:sewingneedle": "sewing needle",
    "base:leathercrudetannedsmall": "small tanned crude leather",
    "base:leathercrudetannedlarge": "large tanned crude leather",
    "base:startfire": "fire starter (lighter, matches, lit candle, lit torch...)",
    "base:log": "log",
    "base:charcoal": "charcoal",
    "base:repairwithglue": "item that can be repaired with glue",
    "base:rollingpin": "rolling pin",
    "base:mixingutensil": "spoon or other mixing utensil",
    "base:bakingfat": "baking fat (butter, lard, margarine, oil...)",
    "base:sugar": "sugar",
    "base:egg": "egg",
    "base:flour": "flour",
    "base:jar": "empty jar",
    "base:barstockquarter": "1/4 iron bar stock",
    "base:crudetongs": "crude tongs",
    "base:metalworkingpliers": "metalworking pliers",
    "base:tongs": "tongs",
    "base:awl": "awl",
    "base:heavythread": "heavy thread",
    "base:thread": "thread",
    "base:scissors": "scissors",
    "base:saw": "saw",
    "base:smallsaw": "small saw",
    "base:crudesaw": "crude saw",
}

# o que a tag no proprio item faz
ITEM_TAGS = {
    "base:scissors": "Counts as **scissors** in every recipe that asks for them.",
    "base:repairwithglue": "Can be repaired with glue (store-bought or [Hide Glue](Hide-Glue)).",
    "base:shear": "Shears sheep like the game's shears.",
    "base:startfire": "Lights fires like a lighter while lit.",
    "base:pliers": "Counts as **pliers** (glassblowing).",
    "base:digplow": "Digs and plows like a garden hoe.",
    "base:removestump": "Pulls tree stumps.",
    "base:removebarricade": "Removes barricade planks.",
    "base:crudetongs": "Counts as **crude tongs** at the forge.",
    "base:isfirefuel": "Burns as fire fuel.",
    "base:cookable": "Goes on a stove or campfire.",
}

STATIONS = {
    "InHandCraft": "In hand, anywhere",
    "AnySurfaceCraft": "Any surface (table, counter, crate...)",
    "PotteryWheel": "Pottery wheel",
    "KilnSmall": "Pottery kiln (small or large)",
    "PrimitiveForge": "Primitive forge",
}
EXTRA_TAGS = {
    "CanBeDoneFromFloor": "can also be done on the floor",
    "CanBeDoneInDark": "works in the dark",
    "CanBeDoneWhileWalking": "can be done while walking",
}
FLAGS = {
    "IsNotDull": "must not be dull",
    "MayDegrade": "wears",
    "MayDegradeLight": "wears a little",
    "MayDegradeVeryLight": "wears very little",
    "IsEmpty": "must be empty",
    "NotEmpty": "must not be empty",
    "NotFull": "must not be full",
    "IsDamaged": "must be damaged",
    "IsUncookedFoodItem": "uncooked",
    "IsCookedFoodItem": "must be cooked",
}


# nomes repetidos no jogo (o EN chama os dois de "Bowl")
ALIASES = {"Base.ClayBowl": "Clay Bowl"}


def item_name(full):
    if full in ALIASES:
        return ALIASES[full]
    if full == "*":
        return "any item"
    if "." not in full:
        full = "Base." + full
    name = MOD_NAMES.get(full) or VANILLA_NAMES.get(full)
    if name:
        return name
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", full.split(".", 1)[1]).replace("_", " ")


def recipe_name(rid):
    return MOD_RECIPES.get(rid) or VANILLA_RECIPES.get(rid) or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", rid).replace("_", " ")


def build_name(rid):
    """Nome da construcao/receita vanilla, com o nivel quando o id tem LvlN (o EN repete o nome nos tres niveis)."""
    name = recipe_name(rid)
    m = re.search(r"Lvl(\d)", rid)
    if m:
        name = re.sub(r"\s*Lvl\s*\d", "", name) + " (level %s)" % m.group(1)
    return name


def tooltip(key):
    return MOD_TOOLTIPS.get(key) or VANILLA_TOOLTIPS.get(key, "").replace("<br>", " ")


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
for _k, _v in blocks(strip_comments(read(os.path.join(SCRIPTS, "HS_override_items.txt"))), "item").items():
    for rid in top_fields(_v).get("LearnedRecipes", "").split(";"):
        if rid.startswith("HS_"):
            MAGAZINES.setdefault(rid, []).append("Base." + _k)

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


ANIMALS = {
    "raccoonkit": "Raccoon kit", "raccoon": "Raccoon", "rabkitten": "Rabbit kitten", "rab": "Rabbit (doe or buck)",
    "lamb": "Lamb", "ewe": "Ewe", "ram": "Ram", "turkey": "Turkey (hen or poult)", "gobbler": "Gobbler",
    "hen": "Hen", "cockerel": "Cockerel / rooster", "piglet": "Piglet", "sow": "Sow", "boar": "Boar",
    "fawn": "Fawn", "doe": "Doe (deer)", "buck": "Buck (deer)", "cowcalf": "Calf", "cow": "Cow", "bull": "Bull",
}


# ---------------------------------------------------------------- paginas

# secoes = categorias do menu de crafting (as mesmas das imagens _steam_<Categoria>.png e da descricao da Workshop),
# mais o menu de construcao e as receitas novas de itens do jogo. Cada pagina fica na categoria do seu item principal.
# (pagina, titulo, itens HS, receitas extra que produzem item vanilla, secao)
PAGES = [
    ("Carving", [
        ("Wooden-Peg", "Wooden Peg", ["HS_WoodenPeg"], []),
        ("Wooden-Wedge", "Wooden Wedge", ["HS_WoodenWedge"], []),
        ("Wooden-Door-Pull", "Wooden Door Pull", ["HS_WoodenHandle"], []),
        ("Wooden-Lever", "Wooden Lever", ["HS_WoodenLever"], []),
        ("Wooden-Gambrel", "Wooden Gambrel", ["HS_WoodenGambrel"], []),
        ("Wooden-Glass-Jacks", "Wooden Glass Jacks", ["HS_WoodenJacks"], []),
        ("Reinforced-Wooden-Tongs", "Reinforced Wooden Tongs", ["HS_ReinforcedWoodenTongs"], []),
        ("Tallow-Sealed-Lid", "Tallow-Sealed Wooden Lid", ["HS_SealedLid"], []),
        ("Bone-Shears", "Bone Shears", ["HS_BoneShears"], []),
        ("Bone-Buckle", "Bone Buckle", ["HS_BoneBuckle"], []),
    ]),
    ("Carpentry", [
        ("Rough-Plank", "Rough Plank", ["HS_RoughPlank"], ["HS_CarveRoughPlank"]),
        ("Leather-Hinge", "Leather Hinge", ["HS_LeatherHinge"], []),
    ]),
    ("Assembly", [
        ("Sharpened-Bone-Comb", "Sharpened Bone Comb", ["HS_BoneShearingCombHead", "HS_BoneShearingComb"], []),
    ]),
    ("Knapping", [
        ("Stone-Hoe", "Stone Hoe", ["HS_StoneHoe"], []),
    ]),
    ("Pottery", [
        ("Clay-Cooking-Pot", "Clay Cooking Pot", ["HS_ClayCookingPotUnfired", "HS_ClayCookingPot", "HS_ClayPotSoup", "HS_ClayPotStew"], ["HS_ServeClayPot"]),
        ("Clay-Frying-Pan", "Clay Frying Pan", ["HS_ClayFryingPanUnfired", "HS_ClayFryingPan", "HS_ClayPanFriedVegetables"], []),
        ("Clay-Baking-Tray", "Clay Baking Tray and Cookies", ["HS_ClayBakingTrayUnfired", "HS_ClayBakingTray", "HS_ClayCookiesChocolateDough",
                                                             "HS_ClayCookieChocolateChipDough", "HS_ClayCookiesOatmealDough",
                                                             "HS_ClayCookiesSugarDough", "HS_ClayCookiesShortbreadDough"], []),
        ("Clay-Oil-Lamp", "Clay Oil Lamp", ["HS_ClayOilLampUnfired", "HS_ClayOilLamp", "HS_ClayOilLampLit"], []),
    ]),
    ("Cooking", [
        ("Animal-Fat", "Animal Fat", ["HS_AnimalFat"], []),
        ("Tallow", "Tallow", ["HS_Tallow"], []),
        ("Hide-Glue", "Hide Glue", ["HS_HideGlue"], []),
        ("Jar-of-Vegetables-in-Fat", "Jar of Vegetables in Fat", ["HS_ConfitJar", "HS_ConfitJar_Open"], []),
    ]),
    ("Fire", [
        ("Improvised-Torch", "Improvised Torch", ["HS_TallowTorch", "HS_TallowTorchLit"], []),
        ("Tallow-Candle", "Tallow Candle", ["HS_TallowCandle", "HS_TallowCandleLit"], []),
    ]),
    ("Tailoring", [
        ("Tallow-Treated-Twine", "Tallow-Treated Twine", ["HS_TreatedTwine"], []),
        ("Leather-Canteen", "Leather Canteen", ["HS_LeatherCanteen"], []),
    ]),
    ("Building menu", [
        ("Leather-Rain-Collector", "Leather Rain Collector", [], ["entity:HS_RainCollector_Leather"]),
    ]),
    ("New recipes for existing items", [
        ("Stone-Mace-Head", "Stone Mace Head (no metal tools)", [], ["HS_MakeStoneMaceHead"]),
        ("Fishing-Net", "Fishing Net (treated twine)", [], ["HS_MakeFishingNetTwine"]),
        ("Wire", "Wire (draw plate)", [], ["HS_DrawWire"]),
    ]),
]

PAGE_OF = {}
for _sec, _pages in PAGES:
    for _slug, _title, _items, _extra in _pages:
        for _it in _items:
            PAGE_OF["Homespun." + _it] = (_slug, _title)

# texto livre de cada pagina (o resto sai dos scripts)
NOTES = {
    "Animal-Fat": "Raw fat you get when butchering an animal. It spoils like meat, so render it into [Tallow](Tallow) soon. "
                  "The amount depends on the animal (based on how fatty its meat is in the base game); the game then scales it by the "
                  "animal's size, the butchering yield and your skill.",
    "Tallow": "Rendered animal fat. It doesn't spoil, and it is the fuel and sealant behind most of the fire and light items. "
              "Lard from the base game works in its place in most recipes.",
    "Improvised-Torch": "A stick wrapped in a rag or leather and soaked in tallow. It only burns while held in hand and goes out when you "
                        "put it away or drop it. It can't be refuelled: when it burns out, make a new one. While lit it lights fires "
                        "like a lighter (campfires, fireplaces, forges, kilns), but not cigarettes.",
    "Tallow-Candle": "A dimmer, shorter-lived candle. Like the store candle it can stay lit in your inventory and lights cigarettes.",
    "Clay-Oil-Lamp": "Hand-shaped clay lamp, fired in a kiln. It comes out of the kiln **empty**: refill it before lighting. "
                     "It doesn't vanish when it runs dry, and each refill needs a new wick. Dimmer than a hurricane lantern, "
                     "and it only works held in hand.",
    "Wooden-Peg": "Carved fastener that replaces nails in simple wooden builds and recipes. Nails still work everywhere. "
                  "See [Vanilla recipes that accept Homespun items](Vanilla-Recipes-Accepting-Homespun-Items) for the full list.",
    "Wooden-Wedge": "Hardwood wedges driven with a maul or heavy hammer to split logs when you have no saw.",
    "Rough-Plank": "Half of a split log. Carve it into a regular plank. Splitting gives 2 planks per log where a saw gives 3.",
    "Leather-Hinge": "Replaces the metal hinge in the level 1 wooden door and the wooden fence gate (and, if the server allows, "
                     "higher-level wooden doors). Metal doors never accept it.",
    "Wooden-Door-Pull": "Replaces the metal door knob in the level 1 wooden door and the wooden fence gate. A door built with it "
                        "has no key.",
    "Leather-Rain-Collector": "A rain collector made with leather instead of a tarp. It holds 60% of what the tarp collector holds. "
                              "Build it from the building menu (Outdoors); it can be rotated.",
    "Bone-Shears": "Bone blades pinned together. They count as scissors (cloth, leather, tailoring), but wear out quickly. "
                   "Repair them with glue.",
    "Sharpened-Bone-Comb": "Made in two steps, like the game's weapons: carve the head, then fit it to a handle. "
                           "Shears sheep without metal, but 2.5 times slower than manual shears, and you need **Animal Care 3** to use it.",
    "Stone-Hoe": "Digs, plows and pulls stumps like a garden hoe, but breaks quickly and hits weakly.",
    "Wooden-Lever": "A heavy carved lever that pulls planks off barricades. It can't force doors open and is a poor weapon.",
    "Wooden-Glass-Jacks": "Green-wood tongs for glassblowing. They count as pliers but burn up fast.",
    "Reinforced-Wooden-Tongs": "Crude tongs for the forge that last a few crafts instead of breaking on the first. They still wear out "
                               "far faster than iron tongs, and don't work where iron tongs are required.",
    "Stone-Mace-Head": "The base game's Stone Mace Head, with a new recipe that needs no metal tools: a stone maul or a heavy hammer (club hammer or sledgehammer), "
                       "and a crude chisel. Same skill as the base recipe, but slower, and the head comes out with **30% less condition**. "
                       "Assemble the mace with the game's own recipe.",
    "Hide-Glue": "Glue boiled from leather scraps or bones. It repairs the same items as store-bought glue, but each repair uses more.",
    "Tallow-Treated-Twine": "Twine greased with tallow. It replaces the wire in the fishing net.",
    "Fishing-Net": "The base game's Fishing Net, made with treated twine instead of wire. Slower than the wire version.",
    "Bone-Buckle": "Carved bone buckle. Works like a buckle in every leather, belt and armor recipe that asks for one.",
    "Wooden-Gambrel": "A carved spreader pole tied with twine. Replaces the large hook in the butcher hook build.",
    "Wire": "In the base game the draw plate can be forged but nothing uses it, and wire only comes from loot. Without wire there is "
            "no large wooden bucket, and without the bucket no Forge. This recipe draws a quarter bar into a spool of wire at the "
            "primitive forge (one spool = 10 nails, the same as forging nails from that iron directly).",
    "Clay-Cooking-Pot": "Shape it on the pottery wheel, fire it in a kiln, then cook soups and stews in it over a fire. Holds 1 L. "
                        "Fits 4 ingredients (the metal pot fits 6) and serves 2 bowls (the metal pot serves up to 4).",
    "Clay-Frying-Pan": "Shape it on the pottery wheel and fire it in a kiln. Holds a stir-fry of up to 3 ingredients "
                       "(the metal pan holds 4). It is not a weapon.",
    "Clay-Baking-Tray": "Shape it on the pottery wheel and fire it in a kiln, then use it for the five cookie recipes. "
                        "The cookie recipes are learned like the base ones (magazine or Cooking 7). Bake the tray, then take the cookies out.",
    "Tallow-Sealed-Lid": "A carved wooden lid sealed with tallow. Single use: it is lost when the jar is opened.",
    "Jar-of-Vegetables-in-Fat": "Vegetables preserved under tallow: no vinegar or salt needed, and it comes out ready (no cooking step), "
                                "but it needs an open fire nearby. It keeps for months, not years like a pickled jar, and it's a bit "
                                "greasy (unhappiness). Opening it gives back only the empty jar.",
    "Leather-Canteen": "A small leather water bag. Holds 0.4 L and cannot be heated.",
}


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
        return "[%s](%s)" % (name, page[0])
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
        d["names"] = [TAGS.get(t, t) for t in what[5:-1].split(";")]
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
    return ", ".join(names[:-1]) + " or " + names[-1]


def flag_note(flags):
    notes = [FLAGS[f] for f in flags if f in FLAGS]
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
                used.append("%s L of water (from any water container)" % w["qty"])
            else:
                used.append("%d × any item that fits the recipe" % i["qty"])
            continue
        text = "%d × %s%s" % (i["qty"], fmt_names(i["names"]), flag_note(i["flags"]))
        if i["qty"] == 1 and i["mode"] == "keep":
            text = "%s%s" % (fmt_names(i["names"])[0].upper() + fmt_names(i["names"])[1:], flag_note(i["flags"]))
        (tools if i["mode"] == "keep" else used).append(text)
    for w in water:
        used.append("%s L of %s" % (w["qty"], w["what"].lower()))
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
            txt = fmt_names([link_item(k) for k in keys]) if keys else "matching result"
            if len(keys) > 1:
                txt += " (matches the input)"
            elif keys and ("Pot" in keys[0] or "Tray" in keys[0] or "Pan" in keys[0]):
                txt += " (empty, back)"
            outs.append("%s × %s" % (qty, txt))
        else:
            flags = re.search(r"flags\[([^\]]*)\]", l)
            extra = ""
            if flags and "HasNoUses" in flags.group(1):
                extra = " (empty)"
            if flags and "EquipSecondary" in flags.group(1):
                extra = " (equipped in hand)"
            outs.append("%s × %s%s" % (qty, link_item(what), extra))
    return outs


def skill_text(value):
    out = []
    for part in value.split(";"):
        s, n = part.split(":")
        out.append("%s %s" % (SKILLS.get(s, s), n))
    return ", ".join(out)


def station_text(r):
    tags = r.get("Tags", r.get("tags", "")).split(";")
    main = [STATIONS[t] for t in tags if t in STATIONS]
    if not main and "Carpentry" in tags:
        main = ["Building menu (placed in the world)"]
    extra = [EXTRA_TAGS[t] for t in tags if t in EXTRA_TAGS]
    txt = ", ".join(main) or "-"
    if extra:
        txt += " (" + ", ".join(extra) + ")"
    if r.get("OnTest") == "RecipeCodeOnTest.openFire":
        txt += "; **needs an open fire nearby** (campfire, fireplace, lit stove...)"
    return txt


def sandbox_name(key):
    return SANDBOX_EN.get("Sandbox_Homespun_" + key, key)


def sandbox_default(key):
    d = SANDBOX_DEFAULTS.get(key, {}).get("default", "?").strip()
    return {"true": "on", "false": "off"}.get(d, d)


def recipe_md(rid, r, title=None):
    md = ["### %s" % (title or recipe_name(rid)), ""]
    used, tools = recipe_rows(r)
    rows = []
    if used:
        rows.append(("Ingredients", "<br>".join(used)))
    if tools:
        rows.append(("Tools (kept)", "<br>".join(tools)))
    rows.append(("Where", station_text(r)))
    if r.get("SkillRequired"):
        rows.append(("Skill required", skill_text(r["SkillRequired"])))
    rows.append(("Time", r.get("time", "50")))
    if r.get("xpAward"):
        rows.append(("XP", skill_text(r["xpAward"])))
    learn = []
    if r.get("NeedToBeLearn") == "true":
        if MAGAZINES.get(rid):
            learn.append("read " + " or ".join(item_name(m) for m in MAGAZINES[rid]))
        if r.get("AutoLearnAny"):
            learn.append("reach " + skill_text(r["AutoLearnAny"]))
        rows.append(("Must be learned", "; ".join(learn) or "yes"))
    outs = outputs_text(r)
    if outs:
        rows.append(("Result", "<br>".join(outs)))
    if r.get("Tooltip") and r["Tooltip"] != "Tooltip_Recipe_OpenFire" and tooltip(r["Tooltip"]):
        rows.append(("Note", tooltip(r["Tooltip"])))
    sb = RECIPE_SANDBOX.get(rid, [])
    if sb:
        rows.append(("Sandbox", "<br>".join("%s (default: %s)" % (sandbox_name(k), sandbox_default(k)) for k in sb)))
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
        rows.append(("Weight", it["Weight"]))
    if it.get("ConditionMax"):
        rows.append(("Durability", it["ConditionMax"]))
    if it.get("_capacity"):
        rows.append(("Capacity", it["_capacity"] + " L"))
    if it.get("LightDistance"):
        rows.append(("Light radius", it["LightDistance"]))
    if it.get("MinDamage"):
        rows.append(("Damage", "%s to %s" % (it["MinDamage"], it["MaxDamage"])))
    if it.get("DaysFresh"):
        rows.append(("Fresh / rotten after", "%s / %s days" % (it["DaysFresh"], it["DaysTotallyRotten"])))
    if it.get("Calories"):
        rows.append(("Calories", it["Calories"]))
    tags = [ITEM_TAGS[t] for t in it.get("Tags", "").split(";") if t in ITEM_TAGS]
    if tags:
        rows.append(("Works as", "<br>".join(tags)))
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
    "peg": lambda lvl: "always" if lvl <= 3 else "only if the server raises *%s* to %d or more" % (sandbox_name("PegMaxWoodwork"), lvl),
    "door1": lambda lvl: "on by default (*%s*)" % sandbox_name("DoorPartsLvl1"),
    "doorX": lambda lvl: "off by default (*%s*)" % sandbox_name("DoorPartsAllLevels"),
    "buckle": lambda lvl: "on by default (*%s*)" % sandbox_name("BoneBuckle"),
    "gambrel": lambda lvl: "on by default (*%s*)" % sandbox_name("WoodenGambrel"),
}


def subs_table(subs, sort_key):
    carp = any(s[6] != "buckle" for s in subs)
    md = ["| Recipe / build | Replaces |%s Accepted |" % (" Carpentry |" if carp else ""),
          "|---|---|%s---|" % ("---|" if carp else "")]
    for kind, rid, lvl, qty, van, hs, rule in sorted(subs, key=sort_key):
        md.append("| %s%s | %d × %s |%s %s |" % (build_name(rid), " (build)" if kind == "build" else "", qty, item_name(van),
                                                 (" %s |" % (lvl or "-")) if carp else "", RULE_TEXT[rule](lvl)))
    md.append("")
    return md


def vanilla_subs_md(full, compact=False):
    subs = subs_for(full)
    if not subs:
        return []
    md = ["## Base-game recipes that accept it", ""]
    if compact:
        on = [s for s in subs if s[6] != "peg" or s[2] <= 3]
        md.append("Accepted in **%d** base-game recipes and builds by default (%d with every sandbox option on). "
                  "See the full list in [Vanilla recipes that accept Homespun items](Vanilla-Recipes-Accepting-Homespun-Items#%s)."
                  % (len(on), len(subs), anchor(item_name(full))))
        md.append("")
        return md
    return md + subs_table(subs, lambda s: (s[2], s[0], build_name(s[1])))


def anchor(text):
    return re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", "-")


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
            if target and target[0] == CURRENT_PAGE[0]:
                continue
            rows.append("- [%s](%s)" % (name, target[0]) if target else "- " + name)
        for evo in EVOLVED.values():
            if evo.get("BaseItem") == full and PAGE_OF.get(evo.get("ResultItem"), (None,))[0] != CURRENT_PAGE[0]:
                rows.append("- %s (cooking: add up to %s ingredients)" % (evo.get("Name"), evo.get("MaxItems")))
    rows = list(dict.fromkeys(rows))
    if not rows:
        return []
    return ["## Used in", ""] + rows + [""]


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
    for _slug, _title, _items, _extra in _pages:
        for _rid in page_recipes(_items, _extra):
            PAGE_FOR_RECIPE.setdefault(_rid, (_slug, _title))

def item_page(slug, title, items, extra):
    CURRENT_PAGE[0] = slug
    main = items[-1] if items else None
    # item principal: o "pronto" (sem Unfired/Lit/Open/comida)
    for it in items:
        if not re.search(r"Unfired|Lit$|_Open$|Soup|Stew|Fried|Dough|Head$", it):
            main = it
            break
    md = []
    head_icon = icon_md(main, 64) if main else (icon_md("HS_RainCollectorLeather", 64) if slug == "Leather-Rain-Collector" else "")
    if head_icon:
        md += [head_icon, ""]
    md += [NOTES.get(slug, ""), ""]
    if main:
        tip = MOD_TOOLTIPS.get(ITEMS[main].get("Tooltip", ""), "")
        if tip:
            md += ["> In game: *%s*" % tip, ""]

    # como conseguir
    md += ["## How to get it", ""]
    if "HS_AnimalFat" in items:
        md += ["Butcher an animal (any butchering method of the base game). Base amount per animal, before the game's "
               "size, yield and skill multipliers:", "",
               "| Animal | Fat (min to max) |", "|---|---|"]
        for name, lo, hi in FAT_TABLE:
            md.append("| %s | %s |" % (ANIMALS.get(name, name), lo if lo == hi else "%s to %s" % (lo, hi)))
        md += ["", "Chicks, rats and mice give none.", ""]
    for rid in page_recipes(items, extra):
        if rid.startswith("entity:"):
            e = ENTITIES[rid[7:]]
            md += recipe_md(rid[7:], e["recipe"], recipe_name(rid[7:]))
            continue
        md += recipe_md(rid, RECIPES[rid])
    for item_id in items:
        for evo_id, evo in EVOLVED.items():
            if evo.get("ResultItem") == "Homespun." + item_id:
                md += ["### %s (%s)" % (evo.get("Name"), item_name("Homespun." + item_id)), "",
                       "Cooking recipe, like the base game's: put water in the %s (at least %s L) and add up to **%s** ingredients, "
                       "then cook it over a fire." % (item_name(evo["BaseItem"]), evo.get("MinimumWater", "0"), evo.get("MaxItems"))
                       if evo.get("MinimumWater") else
                       "Cooking recipe, like the base game's: add up to **%s** ingredients to the %s, then cook it over a fire."
                       % (evo.get("MaxItems"), item_name(evo["BaseItem"])), ""]
    if items and any(i in ("HS_TallowTorch", "HS_ClayOilLamp") for i in items):
        md += ["### Light by friction", "",
               "Right-click the unlit item with a **notched plank** and a **tree branch or wooden rod** in your inventory and pick "
               "*Light by Friction*. It works exactly like lighting a campfire by friction in the base game: same time, same chance, "
               "the stick can break, and the same traits help.", ""]
    if "HS_BoneShearingComb" in items:
        md += ["### Using it", "", "Shear a sheep from the animal's menu as usual, with the comb in your inventory. "
               "Needs **Animal Care 3**; shearing takes 2.5 times longer than with manual shears.", ""]

    # stats
    for item_id in items:
        rows = item_stats(item_id)
        if not rows:
            continue
        md += [("## %s %s" % (icon_md(item_id, 24), item_name("Homespun." + item_id))).replace("##  ", "## ")
               if len(items) > 1 else "## Stats", ""]
        md += ["| | |", "|---|---|"] + ["| **%s** | %s |" % r for r in rows]
        sb = ITEM_SANDBOX.get(item_id, [])
        if sb:
            md.append("| **Sandbox** | %s |" % "<br>".join("%s (default: %s)" % (sandbox_name(k), sandbox_default(k)) for k in sb))
        md.append("")
    if slug == "Leather-Rain-Collector":
        e = ENTITIES["HS_RainCollector_Leather"]
        md += ["## Stats", "", "| | |", "|---|---|", "| **Capacity** | %s L |" % e["fluid"].get("Capacity"), ""]

    md += used_in_md(items)
    for item_id in items:
        md += vanilla_subs_md("Homespun." + item_id, compact=(item_id == "HS_WoodenPeg"))
    return "\n".join(md).rstrip() + "\n"


def subs_page():
    md = ["Some base-game recipes and builds ask for metal parts that Homespun replaces. These keep the original item and "
          "**also** accept the Homespun one, so loot still works. The list is generated from the mod's own tables and "
          "follows the server's sandbox options.", ""]
    by_item = {}
    for s in VANILLA_SUBS:
        by_item.setdefault(s[5], []).append(s)
    for full in ["Homespun.HS_WoodenPeg", "Homespun.HS_LeatherHinge", "Homespun.HS_WoodenHandle",
                 "Homespun.HS_BoneBuckle", "Homespun.HS_WoodenGambrel"]:
        subs = by_item.get(full, [])
        md += ["## %s" % item_name(full), "", "Page: %s" % link_item(full), ""]
        if full == "Homespun.HS_WoodenPeg":
            md += ["Pegs are accepted where the recipe's Carpentry level is at or below *%s* (default %s). "
                   "Higher-level recipes keep needing nails unless the server raises it." % (sandbox_name("PegMaxWoodwork"),
                                                                                           sandbox_default("PegMaxWoodwork")), ""]
        md += subs_table(subs, lambda s: (s[2], s[0], build_name(s[1])))
    md += ["## Magazines", "", "These base-game magazines also teach the Homespun version of their recipe:", ""]
    by_mag = {}
    for rid, mags in MAGAZINES.items():
        for mag in mags:
            by_mag.setdefault(item_name(mag), []).append(rid)
    for mag, rids in sorted(by_mag.items()):
        links = []
        for rid in rids:
            page = PAGE_FOR_RECIPE.get(rid)
            links.append("[%s](%s)" % (recipe_name(rid), page[0]) if page else recipe_name(rid))
        md.append("- **%s**: %s" % (mag, ", ".join(links)))
    md.append("")
    return "\n".join(md)


def sandbox_page():
    md = ["All options are on the **Homespun** page of the sandbox settings. They are read when the world loads, "
          "on the server and on every client, so they work the same in multiplayer.", "",
          "| Option | Default | Range | What it does |", "|---|---|---|---|"]
    for key, f in SANDBOX_DEFAULTS.items():
        rng = "%s to %s" % (f["min"].strip(), f["max"].strip()) if "min" in f else "on / off"
        md.append("| %s | %s | %s | %s |" % (sandbox_name(key), sandbox_default(key), rng,
                                            SANDBOX_EN.get("Sandbox_Homespun_%s_tooltip" % key, "")))
    md.append("")
    return "\n".join(md)


def home_page(version):
    md = ['<img src="%s/workshop/images/banner_hero.png" alt="Homespun: Pre-Industrial Survival">' % RAW, "",
          "Recipe reference for **Homespun: Pre-Industrial Survival** (Project Zomboid, Build 42), version %s." % version, "",
          "Every handmade item has its own page with the full recipe: ingredients, tools, where to craft it, skill, time "
          "and what it gives. Homemade items are always a bit worse than the real thing, and the metal or store-bought "
          "originals keep working everywhere.", "",
          "[Steam Workshop](%s) · [Source code](%s) · [Changelog](%s/blob/main/CHANGELOG.md)" % (WORKSHOP, REPO, REPO), ""]
    for sec, pages in PAGES:
        md += ["## " + sec, "", "| | Item | How you get it |", "|---|---|---|"]
        for slug, title, items, extra in pages:
            main = None
            for it in items:
                if not re.search(r"Unfired|Lit$|_Open$|Soup|Stew|Fried|Dough|Head$", it):
                    main = it
                    break
            ic = icon_md(main) if main else (icon_md("HS_RainCollectorLeather") if slug == "Leather-Rain-Collector" else "")
            how = summary(items, extra)
            md.append("| %s | [%s](%s) | %s |" % (ic, title, slug, how))
        md.append("")
    md += ["## More", "",
           "- [Vanilla recipes that accept Homespun items](Vanilla-Recipes-Accepting-Homespun-Items)",
           "- [Sandbox options](Sandbox-Options)",
           "- [How to read the recipe pages](How-To-Read-Recipes)", ""]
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
        return "Butchering animals"
    rids = page_recipes(items, extra)
    rid = rids[0]
    r = ENTITIES[rid[7:]]["recipe"] if rid.startswith("entity:") else RECIPES[rid]
    where = station_text(r).split(";")[0].split(" (")[0]
    sk = skill_text(r["SkillRequired"]) if r.get("SkillRequired") else ""
    fire = ", open fire" if r.get("OnTest") == "RecipeCodeOnTest.openFire" else ""
    kiln = ", then a kiln" if any(RECIPES.get(x, {}).get("Tags", "").startswith("Kiln") for x in rids) else ""
    return "%s%s%s%s" % (where, fire, kiln, (" · " + sk) if sk else "")


HOWTO = """Each recipe on this wiki is shown as a table, taken straight from the mod's scripts.

| Field | Meaning |
|---|---|
| **Ingredients** | Consumed by the recipe. "A or B" means any one of them; a number in brackets after an item is how many of that item count for the whole amount. |
| **Tools (kept)** | Needed but not consumed. "wears" means the tool loses some condition each time. |
| **Where** | *In hand*: anywhere, from the inventory. *Any surface*: stand next to a table, counter or crate. Pottery wheel, kiln and forge are the base game's workstations. Some recipes also need an open fire nearby. |
| **Skill required** | Minimum skill level to see and craft the recipe. |
| **Time** | Craft time in the game's own units, the same scale as the base recipes (for comparison: the base Make Fishing Net is 150). |
| **XP** | Experience gained per craft. |
| **Must be learned** | Hidden until you read the magazine or reach the skill level shown. |
| **Sandbox** | Server options that change this recipe. See [Sandbox options](Sandbox-Options). |

Names are the English in-game names. The mod is translated into every language the game supports.
"""


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    m = re.search(r"^## \[?v?([\d.]+)", read(os.path.join(ROOT, "CHANGELOG.md")), re.M)
    version = m.group(1) if m else "?"

    # dentro de cada secao: nivel de pericia crescente, depois nome
    PAGES[:] = [(sec, sorted(pages, key=lambda p: (page_level(p[2], p[3]), p[1]))) for sec, pages in PAGES]
    covered = set()
    files = {}
    for sec, pages in PAGES:
        for slug, title, items, extra in pages:
            covered.update(items)
            files[slug] = item_page(slug, title, items, extra)
    missing = set(ITEMS) - covered
    if missing:
        sys.exit("itens sem pagina: " + ", ".join(sorted(missing)))
    missing_r = set(RECIPES) - set(PAGE_FOR_RECIPE)
    if missing_r:
        sys.exit("receitas sem pagina: " + ", ".join(sorted(missing_r)))

    files["Home"] = home_page(version)
    files["Vanilla-Recipes-Accepting-Homespun-Items"] = subs_page()
    files["Sandbox-Options"] = sandbox_page()
    files["How-To-Read-Recipes"] = HOWTO
    side = ["**[Home](Home)**", ""]
    for sec, pages in PAGES:
        side += ["**%s**" % sec, ""] + ["- [%s](%s)" % (t, s) for s, t, i, e in pages] + [""]
    side += ["**More**", "", "- [Vanilla recipes that accept Homespun items](Vanilla-Recipes-Accepting-Homespun-Items)",
             "- [Sandbox options](Sandbox-Options)", "- [How to read the recipes](How-To-Read-Recipes)", ""]
    files["_Sidebar"] = "\n".join(side)
    files["_Footer"] = ("Generated from the mod's scripts by `scripts/gen_wiki.py` (Homespun %s). "
                        "[Workshop](%s) · [Source](%s)\n" % (version, WORKSHOP, REPO))
    for name, text in files.items():
        with open(os.path.join(out, name + ".md"), "w", encoding="utf-8") as f:
            f.write(text)
    print("%d paginas em %s (versao %s)" % (len(files), out, version))


if __name__ == "__main__":
    main()
