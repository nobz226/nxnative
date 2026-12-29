"""Make Pack/Bootup.Nin_NX_NVN.pack.zs with Console_Main's BaseResolution set to 1920x1080 (same SARC layout, same sizes)."""
import os
import struct
import sys

sys.path.insert(0, sys.argv[1] + '/dm/tools')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romfs  # noqa: E402
import zstandard  # noqa: E402
import byml  # noqa: E402

IMG, OUT = sys.argv[2], sys.argv[3]
NAME = 'System/GameGraphics/ModelSceneExtensionParam/Default.game__gfx__ModelSceneExtensionParam.bgyml'


def rd(p):
    with romfs.open(IMG + p, 'rb') as f:
        return f.read()


def sarc_members(data):
    hdr, _, _, doff = struct.unpack_from('<HHII', data, 4)
    count = struct.unpack_from('<H', data, hdr + 6)[0]
    ents, out = hdr + 12, {}
    names_at = ents + 16 * count + 8
    for i in range(count):
        _, attr, s, e = struct.unpack_from('<IIII', data, ents + 16 * i)
        no = names_at + (attr & 0xffff) * 4
        out[data[no:data.index(b'\0', no)].decode()] = (doff + s, doff + e)
    return out


zd = zstandard.ZstdDecompressor()
dicts = {}
dic_raw = zd.decompress(rd('/Pack/ZsDic.pack.zs'), max_output_size=1 << 28)
for n, (s, e) in sarc_members(dic_raw).items():
    dicts[n] = dic_raw[s:e]
pack_dict = zstandard.ZstdCompressionDict(dicts['pack.zsdic'])

src = rd('/Pack/Bootup.Nin_NX_NVN.pack.zs')
pack = bytearray(zstandard.ZstdDecompressor(dict_data=pack_dict).decompress(src, max_output_size=1 << 30))
s, e = sarc_members(pack)[NAME]
member = bytes(pack[s:e])
assert member[:2] == b'YB', 'member is not a plain BYML'

root = byml.Byml(member).root
cm = root['ResolutionParam']['Console_Main']
fix = bytearray(member)
for axis, want in (('X', 1920), ('Y', 1080)):
    kind, old, at = cm['BaseResolution'][axis]
    assert kind == 'int', kind
    print(f'Console_Main BaseResolution.{axis}: {old} -> {want}')
    struct.pack_into('<i', fix, at, want)
check = byml.Byml(bytes(fix)).root['ResolutionParam']['Console_Main']
assert check['BaseResolution']['X'][1] == 1920 and check['BaseResolution']['Y'][1] == 1080
assert check['FinalImageResolution']['X'][1] == 1920 and check['ResolutionLevelPaletteType'] == 'Console_900'
pack[s:e] = fix

frame = zstandard.get_frame_parameters(src)
cz = zstandard.ZstdCompressor(level=16, dict_data=pack_dict, write_dict_id=True, write_content_size=True)
out = cz.compress(bytes(pack))
assert zstandard.get_frame_parameters(out).dict_id == frame.dict_id, (frame.dict_id,)
assert zstandard.ZstdDecompressor(dict_data=pack_dict).decompress(out) == bytes(pack)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'wb') as f:
    f.write(out)
print('original', len(src), 'bytes, dict id', frame.dict_id, '; new', len(out), 'bytes; decompressed', len(pack), 'bytes (unchanged size)')
diff = sum(1 for a, b in zip(member, fix) if a != b)
print('bytes changed in the member:', diff)
