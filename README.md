# Homespun: Pre-Industrial Survival

Mod de Project Zomboid (Build 42, versionMin 42.22) para sobreviver 100% na natureza:
substitutos feitos à mão, sempre mais fracos que a versão de metal, para itens que hoje
dependem de loot industrial. Itens de metal continuam aceitos em todas as receitas.
Compatível com multiplayer. Módulo e mod id: `Homespun`, prefixo `HS_`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `Homespun/` | o mod pronto para jogar (`42/` + `common/`), inclusive os arquivos gerados |
| `art/blender/` | scripts Blender que geram modelos, texturas, ícones e o tileset |
| `art/branding/` | imagens-fonte (poster, preview, vitrines) |
| `art/tiles/` | fonte do tileset `homespun_01` (entrada do pz-pack) |
| `scripts/` | `gen_pegs.py`: gera a sobrescrita "prego OU cavilha" |
| `workshop/` | página da Steam Workshop e script de montagem do upload |
| `tools/`, `vanilla-ref/` | ficam fora do git; ver o README de cada uma |

## Arquivos gerados (não editar à mão)

| Arquivo | Gerado por |
|---|---|
| `Homespun/42/media/scripts/HS_models.txt`, `media/models_X/WorldItems/*.fbx`, `media/textures/**/HS_*.png`, `art/renders/` | `art/blender/make_models.py` |
| `Homespun/42/media/homespun.tiles`, `media/texturepacks/homespun.pack`, `art/tiles/` | `art/blender/make_tiles.py` (usa `tools/pz-pack`) |
| `Homespun/42/icon.png`, `art/branding/icon.png` | `art/blender/make_branding.py` |
| `Homespun/42/media/lua/shared/HS_NailRecipes.lua` | `scripts/gen_pegs.py` (lê `vanilla-ref/`) |

Poster, preview e vitrines são imagens feitas à parte e não são geradas por script.

## Comandos (na raiz do projeto)

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
$BLENDER -b -P art/blender/make_models.py   -- "$PWD"
$BLENDER -b -P art/blender/make_tiles.py    -- "$PWD"
$BLENDER -b -P art/blender/make_branding.py -- "$PWD"
python3 scripts/gen_pegs.py          # depois de atualizar vanilla-ref com uma versão nova do jogo
sh workshop/build_workshop.sh        # monta ~/Zomboid/Workshop/Homespun para o upload
```

## Versões

Um commit por mudança lógica; uma tag por versão publicada na Workshop (`v0.1.0`, ...),
igual ao `modversion` do `Homespun/42/mod.info`.
