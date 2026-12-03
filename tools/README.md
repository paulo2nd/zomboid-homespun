# tools/ (fora do git)

Ferramentas de terceiros, cada uma com o próprio repositório. Para recriar:

```sh
cd tools
git clone https://github.com/ScottyThePilot/pz-pack
(cd pz-pack && cargo build --release)   # gera target/release/pz-pack-tool, usado por art/blender/make_tiles.py
git clone https://github.com/timbaker/tiled tilezed-src   # TileZed, só referência do formato .tiles
```
