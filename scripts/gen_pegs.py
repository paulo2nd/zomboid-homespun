"""Gera a sobrescrita "prego OU cavilha" do Homespun a partir de vanilla-ref.

Uso (na raiz do projeto):  python3 scripts/gen_pegs.py
Rodar de novo sempre que vanilla-ref for atualizado com scripts de uma versao nova do jogo.

Saida (nao editar a mao):
  mod/42/media/lua/shared/HS_NailRecipes.lua   clear + Load + OnScriptsLoaded em craftRecipes e construcoes.
Por que tudo em Lua: redeclarar craftRecipe em script SOMA os inputs e quebra o load; redeclarar entity
da "Tile duplicate" para cada sprite, que o modo debug tolera mas o jogo normal recusa (teste de 2026-12-02).

So mexe em linhas cujo UNICO item e Base.Nails, Base.Hinge, Base.Doorknob, Base.LargeHook ou Base.Buckle (caixas, anzol, reciclagem ficam de fora).
Resultado do teste que justifica a divisao: docs/teste-fase1-prego.md.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'vanilla-ref', 'scripts', 'generated')
OUT_LUA = os.path.join(ROOT, 'mod', '42', 'media', 'lua', 'shared', 'HS_NailRecipes.lua')

LINE = re.compile(r'^(\s*item (\d+) )\[(Base\.\w+)\](.*)$')
# item vanilla -> (lista nova, item Homespun). O nosso vem primeiro (o jogo consome na ordem: ISBuildIsoEntity
# parseObjectInfo), exceto a macaneta: a de metal fica primeiro para a porta ainda ganhar chave.
SUBS = {
    'Base.Nails': ('[Homespun.HS_WoodenPeg;Base.Nails]', 'Homespun.HS_WoodenPeg'),
    'Base.Hinge': ('[Homespun.HS_LeatherHinge;Base.Hinge]', 'Homespun.HS_LeatherHinge'),
    'Base.Doorknob': ('[Base.Doorknob;Homespun.HS_WoodenHandle]', 'Homespun.HS_WoodenHandle'),
    # Lote 5 (gaps/07-forja-rodada-2.md): forquilha de madeira no gancho de acougue; fivela de osso em todo lugar.
    'Base.LargeHook': ('[Homespun.HS_WoodenGambrel;Base.LargeHook]', 'Homespun.HS_WoodenGambrel'),
    'Base.Buckle': ('[Homespun.HS_BoneBuckle;Base.Buckle]', 'Homespun.HS_BoneBuckle'),
}
ONLY = {'Base.LargeHook': {'ButcherHook'}}
# Dobradica/puxador so em portas e portoes de MADEIRA (nunca metal). door1 = nivel 1 (padrao ligado),
# doorX = niveis 2, 3 e porta dupla (sandbox, padrao desligado).
DOORS = {'WoodenDoorLvl1': 'door1', 'WoodFenceGate': 'door1',
         'WoodenDoorLvl2': 'doorX', 'WoodenDoorLvl3': 'doorX', 'DoubleDoor': 'doorX'}

# Cavilha: o filtro por nivel e feito em tempo de jogo pela opcao de sandbox PegMaxWoodwork (padrao 3).
# Aqui so sai o que nunca leva cavilha (Paulo, 2026-12-02): prego como ponta de arma/armadura e o piano.
NO_PEG = {'NailSpikeWeapon', 'NailSpikeSmallWeapon', 'SpikeArmorWelding', 'SpikePadding', 'SpikePaddingLarge', 'Piano'}
LEVEL = re.compile(r'lvl\s*_?([23])', re.I)
SKILL = re.compile(r'SkillRequired\s*=\s*([^,\n]+)')


def woodwork(name, block):
    """Nivel de Woodwork da receita. Nivel 2/3 no nome conta pelo menos 4, para o padrao 3 seguir deixando de fora."""
    m = SKILL.search('\n'.join(block))
    ww = re.search(r'Woodwork:(\d+)', m.group(1)) if m else None
    ww = int(ww.group(1)) if ww else 0
    return max(ww, 4) if LEVEL.search(name) else ww


def sub(name, line):
    """(linha nova, item vanilla, item nosso, tipo) se a linha pede so um item que trocamos nesta receita."""
    m = LINE.match(line)
    if not m or m.group(3) not in SUBS:
        return None
    new, ours = SUBS[m.group(3)]
    if m.group(3) == 'Base.Nails':
        if name in NO_PEG:
            return None
        kind = 'peg'
    elif m.group(3) in ('Base.LargeHook', 'Base.Buckle'):
        if m.group(3) in ONLY and name not in ONLY[m.group(3)]:
            return None
        kind = 'gambrel' if m.group(3) == 'Base.LargeHook' else 'buckle'
    else:
        kind = DOORS.get(name)
        if not kind:
            return None
    return m.group(1) + new + m.group(4), m.group(3), ours, kind


HEAD = re.compile(r'^\s*(entity|craftRecipe)\s+(\w+)\s*$')


def blocks(lines):
    """(tipo, nome, linhas) de cada entity/craftRecipe de nivel de modulo. Chaves ficam sozinhas na linha no vanilla."""
    i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        j, depth = i + 1, 0
        while True:
            depth += lines[j].count('{') - lines[j].count('}')
            if depth == 0 and '}' in lines[j]:
                break
            j += 1
        yield m.group(1), m.group(2), lines[i:j + 1]
        i = j + 1


def input_lines(block):
    """linhas de dentro do bloco inputs { } (so as de item/fluid/energy, sem as chaves)."""
    start = next(k for k, l in enumerate(block) if l.strip() == 'inputs')
    end = next(k for k in range(start + 2, len(block)) if block[k].strip() == '}')
    return block[start + 2:end]


def lua_str(s):
    assert ']==]' not in s
    return '[==[' + s + ']==]'


def main():
    entities, recipes, seen = [], [], set()
    for dp, _, fns in sorted(os.walk(SRC)):
        for fn in sorted(fns):
            if not fn.endswith('.txt'):
                continue
            lines = open(os.path.join(dp, fn), encoding='utf-8').read().split('\n')
            for kind, name, block in blocks(lines):
                if not any(sub(name, l) for l in block):
                    continue
                assert (kind, name) not in seen, f'duplicado: {kind} {name}'
                seen.add((kind, name))
                ins = input_lines(block)
                subs = [(k, int(LINE.match(l).group(2)), sub(name, l)) for k, l in enumerate(ins) if sub(name, l)]
                (entities if kind == 'entity' else recipes).append((name, woodwork(name, block), ins, subs))

    with open(OUT_LUA, 'w', encoding='utf-8') as f:
        f.write('-- GERADO por scripts/gen_pegs.py a partir de vanilla-ref. Nao editar a mao.\n'
                f'-- {len(recipes)} craftRecipes e {len(entities)} construcoes vanilla com prego, dobradica ou macaneta trocaveis.\n'
                '-- O que vale de fato e decidido em tempo de jogo pelas opcoes de sandbox (ver o fim do arquivo).\n'
                '-- Por que Lua: redeclarar em script soma os inputs (craftRecipe) ou da "Tile duplicate" (entity).\n'
                '-- Fica em shared/ porque no B42 o craft e validado no servidor.\n\n'
                '-- id = { woodwork, { linhas de input vanilla }, { {indice0, qtd, item vanilla, item Homespun, tipo, linha nova}, ... } }\n')
        for var, items in (('RECIPES', recipes), ('ENTITIES', entities)):
            f.write(f'local {var} = {{\n')
            for name, ww, ins, subs in items:
                vl = ', '.join(lua_str(l) for l in ins)
                sl = ', '.join('{%d, %d, "%s", "%s", "%s", %s}' % (k, n, v, o, kd, lua_str(nl)) for k, n, (nl, v, o, kd) in subs)
                f.write(f'    {name} = {{ {ww}, {{ {vl} }}, {{ {sl} }} }},\n')
            f.write('}\n\n')
        f.write(open(os.path.join(os.path.dirname(__file__), 'gen_pegs_runtime.lua'), encoding='utf-8').read())

    allr = entities + recipes
    print(f'{len(entities)} entities, {len(recipes)} craftRecipes')
    for lim in (1, 3, 10):
        print(f'cavilha com PegMaxWoodwork={lim}:', sum(1 for _, ww, _, subs in allr if ww <= lim and any(s[2][3] == 'peg' for s in subs)))


if __name__ == '__main__':
    main()
