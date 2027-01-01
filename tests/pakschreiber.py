"""Writes a data.pak with the real layout, every second file packed. For tests only."""
import struct, zlib


def pak(ziel, inhalt):
    """inhalt: {name: bytes}"""
    daten, baum, ab = [], {}, 12 + 8 + 28 + 8
    for i, (n, b) in enumerate(inhalt.items()):
        g, o = zlib.compress(b) if i % 2 else b, baum
        *ordner, name = n.split('/')
        for x in ordner:
            o = o.setdefault(x, {})
        o[name] = (ab, len(g), len(b), 0x106 if i % 2 else 0)
        daten.append(g)
        ab += len(g)

    def knoten(n, x):
        k = bytes([0 if isinstance(x, dict) else 1, len(n.encode())]) + n.encode()
        if isinstance(x, dict):
            return k + struct.pack('<I', len(x)) + b''.join(knoten(*y) for y in x.items())
        return k + struct.pack('<IIII', *x[:3], 0) + struct.pack('>I', x[3]) + b'\0\0\0\0'
    d, f = b''.join(daten), knoten('', baum)
    ziel.write_bytes(b'FORM\0\0\0\0PAC1HEAD' + struct.pack('>I', 28) + b'\0' * 28 + b'DATA' + struct.pack('>I', len(d)) + d + b'FILE' + struct.pack('>I', len(f)) + f)
