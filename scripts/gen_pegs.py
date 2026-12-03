"""Gera a sobrescrita "prego OU cavilha" do Homespun a partir de vanilla-ref.

Uso (na raiz do projeto):  python3 scripts/gen_pegs.py
Rodar de novo sempre que vanilla-ref for atualizado com scripts de uma versao nova do jogo.

Saida (nao editar a mao):
  Homespun/42/media/lua/shared/HS_NailRecipes.lua   clear + Load + OnScriptsLoaded em craftRecipes e construcoes.
Por que tudo em Lua: redeclarar craftRecipe em script SOMA os inputs e quebra o load; redeclarar entity
da "Tile duplicate" para cada sprite, que o modo debug tolera mas o jogo normal recusa (teste de 2026-12-02).

So mexe em linhas cujo UNICO item e Base.Nails (caixas, anzol, reciclagem ficam de fora).
Resultado do teste que justifica a divisao: docs/teste-fase1-prego.md.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'vanilla-ref', 'scripts', 'generated')
OUT_LUA = os.path.join(ROOT, 'Homespun', '42', 'media', 'lua', 'shared', 'HS_NailRecipes.lua')

LINE = re.compile(r'^(\s*item (\d+) )\[(Base\.\w+)\](.*)$')
# item vanilla -> item Homespun, e em quais receitas/construcoes vale (None = todas).
# O nosso vem primeiro na lista (o jogo consome na ordem: ISBuildIsoEntity parseObjectInfo), exceto a macaneta:
# a de metal fica primeiro para a porta ainda ganhar chave quando o jogador tiver uma.
# so o nivel 1 (Paulo, 2026-12-02): porta Lvl1 e portao de cerca pedem Woodwork 3; a porta dupla pede 4 e ficou de fora
WOODEN_DOORS = {'WoodenDoorLvl1', 'WoodFenceGate'}
SUBS = {
    'Base.Nails': ('[Homespun.HS_WoodenPeg;Base.Nails]', 'Homespun.HS_WoodenPeg', None),
    'Base.Hinge': ('[Homespun.HS_LeatherHinge;Base.Hinge]', 'Homespun.HS_LeatherHinge', WOODEN_DOORS),
    'Base.Doorknob': ('[Base.Doorknob;Homespun.HS_WoodenHandle]', 'Homespun.HS_WoodenHandle', WOODEN_DOORS),
}


# Cavilha so nas coisas simples (Paulo, 2026-12-02): Woodwork ate 3 e nenhum nivel 2/3 no nome.
MAX_WOODWORK = 3
LEVEL = re.compile(r'lvl\s*_?([23])', re.I)
SKILL = re.compile(r'SkillRequired\s*=\s*([^,\n]+)')


# Excecoes que passam no criterio de Woodwork mas nao fazem sentido com cavilha (Paulo, 2026-12-02):
# prego como ponta de arma/armadura e o piano.
NO_PEG = {'NailSpikeWeapon', 'NailSpikeSmallWeapon', 'SpikeArmorWelding', 'SpikePadding', 'SpikePaddingLarge', 'Piano'}


def simple(name, block):
    if LEVEL.search(name) or name in NO_PEG:
        return False
    m = SKILL.search('\n'.join(block))
    ww = re.search(r'Woodwork:(\d+)', m.group(1)) if m else None
    return not ww or int(ww.group(1)) <= MAX_WOODWORK


def sub(name, line):
    """(linha nova, (item vanilla, item nosso)) se a linha pede so um item que trocamos nesta receita, senao None."""
    m = LINE.match(line)
    if not m or m.group(3) not in SUBS:
        return None
    new, ours, only = SUBS[m.group(3)]
    if only is not None and name not in only:
        return None
    return m.group(1) + new + m.group(4), (m.group(3), ours)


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
    entities, recipes, seen, skipped = [], [], set(), []
    for dp, _, fns in sorted(os.walk(SRC)):
        for fn in sorted(fns):
            if not fn.endswith('.txt'):
                continue
            lines = open(os.path.join(dp, fn), encoding='utf-8').read().split('\n')
            for kind, name, block in blocks(lines):
                if not any(sub(name, l) for l in block):
                    continue
                if not simple(name, block):
                    skipped.append(name)
                    continue
                assert (kind, name) not in seen, f'duplicado: {kind} {name}'
                seen.add((kind, name))
                ins = input_lines(block)
                subs = [(k, int(LINE.match(l).group(2)), sub(name, l)) for k, l in enumerate(ins) if sub(name, l)]
                changed = [(k, n, s[1][0], s[1][1]) for k, n, s in subs]
                new = [(sub(name, l) or (l,))[0] for l in ins]
                (entities if kind == 'entity' else recipes).append((name, len(ins), changed, new))

    with open(OUT_LUA, 'w', encoding='utf-8') as f:
        f.write('-- GERADO por scripts/gen_pegs.py a partir de vanilla-ref. Nao editar a mao.\n'
                f'-- {len(recipes)} craftRecipes e {len(entities)} construcoes vanilla: a linha de prego passa a aceitar cavilha.\n'
                '-- Por que Lua: redeclarar em script soma os inputs (craftRecipe) ou da "Tile duplicate" (entity).\n'
                '-- Fica em shared/ porque no B42 o craft e validado no servidor.\n\n'
                '-- id = { linhas de input esperadas, { {indice0, qtd, item vanilla, item Homespun}, ... }, novo bloco inputs }\n'
                )
        for var, items in (('RECIPES', recipes), ('ENTITIES', entities)):
            f.write(f'local {var} = {{\n')
            for name, n, nails, new in items:
                idx = ', '.join('{%d, %d, "%s", "%s"}' % x for x in nails)
                f.write(f'    {name} = {{ {n}, {{ {idx} }}, {lua_str(chr(10).join(new))} }},\n')
            f.write('}\n\n')
        f.write(open(os.path.join(os.path.dirname(__file__), 'gen_pegs_runtime.lua'), encoding='utf-8').read())

    print(f'{len(entities)} entities, {len(recipes)} craftRecipes; fora (Woodwork > {MAX_WOODWORK} ou nivel 2/3): {len(skipped)}')
    print('DENTRO:', ' '.join(sorted(n for n, *_ in entities + recipes)))
    print('FORA:', ' '.join(sorted(skipped)))


if __name__ == '__main__':
    main()
