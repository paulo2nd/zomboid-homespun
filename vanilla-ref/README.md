# vanilla-ref/ (fora do git)

Cópias de arquivos do Project Zomboid (direitos autorais da The Indie Stone), usadas como referência
e como entrada de `scripts/gen_pegs.py` e `art/blender/make_models.py`. Não versionar.

Origem no Mac: `~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media/`

| Pasta aqui | O que copiar |
|---|---|
| `scripts/` | `media/scripts/` inteira (inclui `generated/`) |
| `lua/` | `media/lua/` |
| `models/` | modelos vanilla usados como referência de escala (`.x`, `.fbx`, `.png`) |
| `tiles/` | `newtiledefinitions.tiles` e afins |
| `pack_unpacked/` | páginas de `.pack` vanilla extraídas com o pz-pack |

Atualize ao mudar de versão do jogo e rode `python3 scripts/gen_pegs.py` de novo.
