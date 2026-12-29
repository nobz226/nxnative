"""Minimal little-endian BYML (v7) reader that also records each scalar's file offset."""
import struct


class Byml:
    def __init__(self, data):
        assert data[:2] == b'YB', data[:2]
        self.d = data
        _, kt, st, root = struct.unpack_from('<HIII', data, 2)
        self.keys = self._strtab(kt) if kt else []
        self.strs = self._strtab(st) if st else []
        self.root = self.node(data[root], root)

    def _strtab(self, off):
        d = self.d
        n = int.from_bytes(d[off + 1:off + 4], 'little')
        out = []
        for i in range(n):
            s = struct.unpack_from('<I', d, off + 4 + 4 * i)[0] + off
            out.append(d[s:d.index(b'\0', s)].decode('utf-8', 'replace'))
        return out

    def value(self, t, at):
        d = self.d
        v = struct.unpack_from('<I', d, at)[0]
        if t in (0xC0, 0xC1, 0xC8, 0xC9):
            return self.node(t, v)
        if t == 0xA0: return self.strs[v]
        if t == 0xD0: return ('bool', bool(v), at)
        if t == 0xD1: return ('int', struct.unpack_from('<i', d, at)[0], at)
        if t == 0xD2: return ('float', struct.unpack_from('<f', d, at)[0], at)
        if t == 0xD3: return ('uint', v, at)
        if t in (0xD4, 0xD5, 0xD6):
            fmt = {0xD4: '<q', 0xD5: '<Q', 0xD6: '<d'}[t]
            return (fmt, struct.unpack_from(fmt, d, v)[0], v)
        if t == 0xFF: return None
        return ('type%02x' % t, v, at)

    def node(self, t, off):
        d = self.d
        assert d[off] == t, (hex(d[off]), hex(t), off)
        n = int.from_bytes(d[off + 1:off + 4], 'little')
        if t == 0xC0:
            types = d[off + 4:off + 4 + n]
            base = off + 4 + ((n + 3) & ~3)
            return [self.value(types[i], base + 4 * i) for i in range(n)]
        if t == 0xC1:
            out = {}
            for i in range(n):
                e = off + 4 + 8 * i
                k = int.from_bytes(d[e:e + 3], 'little')
                out[self.keys[k]] = self.value(d[e + 3], e + 4)
            return out
        raise ValueError(hex(t))


def dump(v, ind=0, out=None):
    out = out if out is not None else []
    p = '  ' * ind
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)):
                out.append(f'{p}{k}:'); dump(x, ind + 1, out)
            else:
                out.append(f'{p}{k}: {x}')
    elif isinstance(v, list):
        for i, x in enumerate(v):
            if isinstance(x, (dict, list)):
                out.append(f'{p}- [{i}]'); dump(x, ind + 1, out)
            else:
                out.append(f'{p}- {x}')
    return out
