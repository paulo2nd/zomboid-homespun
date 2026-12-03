"""Le um FBX binario e mostra o maior valor absoluto dos vertices e o UnitScaleFactor.
Uso: python3 -I art/blender/fbx_extent.py arquivo.fbx [...]
Serve para conferir a unidade que o jogo vai ler (o PZ ignora o UnitScaleFactor)."""
import struct, sys, zlib


def arrays(b, key):
    i = 0
    while (i := b.find(key, i)) != -1:
        p = i + len(key)
        if b[p:p + 1] == b"d":
            n, enc, clen = struct.unpack_from("<III", b, p + 1)
            raw = b[p + 13:p + 13 + clen]
            raw = zlib.decompress(raw) if enc == 1 else raw
            yield struct.unpack(f"<{n}d", raw[:8 * n])
        i = p


for f in sys.argv[1:]:
    b = open(f, "rb").read()
    v = [abs(x) for a in arrays(b, b"Vertices") for x in a]
    u = b.find(b"UnitScaleFactor")
    usf = None
    if u != -1:  # propriedade P: nome, tipo, ..., valor double depois de 'D'
        d = b.find(b"D", u + 15)
        usf = struct.unpack_from("<d", b, d + 1)[0]
    print(f.split("/")[-1], "max|v| =", round(max(v), 4) if v else None, "UnitScaleFactor =", usf)
