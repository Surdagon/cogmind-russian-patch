"""Phase18b: restore internal name KEYS to English.

Particles name records come in pairs: [len][key][len][display] with
identical EN strings. Earlier steps patched BOTH copies to RU, which
broke exe-side lookups by English literals (e.g. "TF Node" label
construction in the BS::initialize path -> null result -> AV at
0x6D8E67 on dialog close / terminal confirm). Restore first copies
(keys) from pristine particles; display copies stay RU.
item.bin / entity.bin name strings are keys only (display names live
in particles) -> restore both files to pristine bytes.
Runs after apply_probe34_combatlog.py, before patch_dialogue.py.
"""
import gzip, os, pathlib, struct, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

def find_pairs(data):
    pairs = []
    i = 0
    while i < len(data) - 8:
        ln = struct.unpack('<I', data[i:i+4])[0]
        if 0 < ln < 80 and i + 8 + 2 * ln <= len(data):
            txt = data[i+4:i+4+ln]
            if all(32 <= c < 127 for c in txt) and any(c != 32 for c in txt):
                ln2 = struct.unpack('<I', data[i+4+ln:i+8+ln])[0]
                if ln2 == ln and data[i+8+ln:i+8+2*ln] == txt:
                    pairs.append((i, ln))
                    i += 8 + 2 * ln
                    continue
        i += 1
    return pairs

orig_p = gzip.decompress((BACKUP / 'particles.bin').read_bytes())
built = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
assert len(built) == len(orig_p)
pairs = find_pairs(orig_p)
changed = 0
for off, ln in pairs:
    o = orig_p[off+4:off+4+ln]
    if bytes(built[off+4:off+4+ln]) != o:
        built[off+4:off+4+ln] = o
        changed += 1
print(f'particles key copies restored: {changed} (pairs {len(pairs)})')
gz = gzip.compress(bytes(built), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_keysrestored.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(built)

for name in ['item.bin', 'entity.bin']:
    (GAME / 'data' / name).write_bytes((BACKUP / name).read_bytes())
    print(f'{name} restored to pristine')
print('particles hash', __import__('hashlib').sha256(gz).hexdigest().upper()[:12])
