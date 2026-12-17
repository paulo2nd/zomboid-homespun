# Homespun: building and contributing (notas técnicas)

Mod de Project Zomboid (Build 42, versionMin 42.22) para sobreviver 100% na natureza:
substitutos feitos à mão, sempre mais fracos que a versão de metal, para itens que hoje
dependem de loot industrial. Itens de metal continuam aceitos em todas as receitas.
Compatível com multiplayer. Módulo e mod id: `Homespun`, prefixo `HS_`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `mod/` | o mod pronto para jogar (`42/` + `common/`; vira `Contents/mods/Homespun` na Workshop), inclusive os arquivos gerados |
| `art/blender/` | scripts Blender que geram modelos, texturas, ícones e o tileset |
| `art/branding/` | imagens-fonte (poster, preview, vitrines) |
| `art/tiles/` | fonte do tileset `homespun_01` (entrada do pz-pack) |
| `scripts/` | `gen_pegs.py`: gera a sobrescrita "prego OU cavilha"; `gen_wiki.py`: gera as páginas da wiki |
| `workshop/` | página da Steam Workshop e script de montagem do upload |

## Arquivos gerados (não editar à mão)

| Arquivo | Gerado por |
|---|---|
| `mod/42/media/scripts/HS_models.txt`, `media/models_X/WorldItems/*.fbx`, `media/textures/**/HS_*.png`, `art/renders/` | `art/blender/make_models.py` |
| `mod/42/media/homespun.tiles`, `media/texturepacks/homespun.pack`, `art/tiles/` | `art/blender/make_tiles.py` (usa `tools/pz-pack`) |
| `mod/42/media/lua/shared/HS_NailRecipes.lua` | `scripts/gen_pegs.py` (lê `vanilla-ref/`) |
| páginas da wiki (`wiki/`, repositório próprio `zomboid-homespun.wiki.git`) | `scripts/gen_wiki.py` (lê `mod/` e os nomes em inglês de `vanilla-ref/lua/shared/Translate/EN/`) |

Poster, preview e vitrines são imagens feitas à parte e não são geradas por script. O `mod/42/icon.png` é o `poster.png` reduzido para 128x128 (`sips -z 128 128 mod/42/poster.png --out mod/42/icon.png`).

## Requisitos para regerar (fora do repositório)

Quatro scripts usam pastas locais que não vão para o git:

| Pasta local | Usada por | Como recriar |
|---|---|---|
| `vanilla-ref/scripts/` | `scripts/gen_pegs.py` | copiar `media/scripts/` do jogo (inclui `generated/`) |
| `vanilla-ref/lua/shared/Translate/EN/` | `scripts/gen_wiki.py` | copiar `media/lua/shared/Translate/EN/` do jogo |
| `vanilla-ref/models/` | `art/blender/make_models.py` | malhas vanilla de referência de escala (`Candle`, `HandTorch`, `Log`, `Plank`, `JarLid`...) |
| `tools/pz-pack/` | `art/blender/make_tiles.py` | `git clone https://github.com/ScottyThePilot/pz-pack` e `cargo build --release` |

Os arquivos do jogo são da The Indie Stone e não podem ser redistribuídos; no Mac ficam em
`~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media/`.

## Comandos (na raiz do projeto)

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
$BLENDER -b -P art/blender/make_models.py   -- "$PWD"
$BLENDER -b -P art/blender/make_tiles.py    -- "$PWD"
python3 scripts/gen_pegs.py          # depois de atualizar vanilla-ref com uma versão nova do jogo
python3 scripts/gen_wiki.py wiki     # a cada versão; wiki/ é o clone da wiki (fora do git do mod): commit e push lá
sh workshop/build_workshop.sh        # monta ~/Zomboid/Workshop/Homespun para o upload
```

Para testar no jogo, rode o `build_workshop.sh`: o jogo carrega o mod direto da pasta de envio (`~/Zomboid/Workshop/Homespun`). Rode de novo a cada mudança e só envie pela Workshop quando estiver testado. Não deixe outra cópia em `~/Zomboid/mods/Homespun` nem a inscrição da Workshop ativa: com o mesmo id, o jogo carrega só uma delas e fica difícil saber qual.

## Versões

Um commit por mudança lógica; uma tag por versão publicada na Workshop (`v0.1.0`, ...),
igual ao `modversion` do `mod/42/mod.info`.

## Licença

Pode copiar, modificar e redistribuir, inclusive em outros mods, **desde que dê o crédito**
("Homespun, por Darksome — github.com/paulo2nd/zomboid-homespun").

- **Código** (`.lua`, `.py`, `.sh`, scripts `.txt` e traduções `.json` do mod): [MIT](LICENSE).
- **Arte e textos** (modelos `.fbx`, texturas e ícones `.png`, tileset, imagens de `art/` e `workshop/`,
  descrição da Workshop): [CC BY 4.0](LICENSE-ART.md).
- **Exceção:** trechos copiados dos scripts do jogo (a lista vanilla de fontes de fogo em `HS_ItemOverrides.lua` e as linhas de
  receita vanilla em `HS_NailRecipes.lua`) continuam da The Indie Stone e não entram nessas licenças.
