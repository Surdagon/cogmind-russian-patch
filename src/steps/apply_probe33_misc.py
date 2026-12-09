"""Phase13b micro-batch, on probe32 exe + pristine particles:
- exe 'Arc' label @8403104 -> 'ДУГ' (weapon DATA panel)
- particles summary '-1 recoil from each weapon, and immunity to
  knockback.' (35 occ, len-field) -> RU
"""
import gzip, os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
data = bytearray(EXE.read_bytes())
print('base exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

off, old, ru = 8403104, b'Arc', 'ДУГ'
enc = G.encode(ru)
assert bytes(data[off:off+len(old)]) == old, bytes(data[off:off+len(old)])
data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
print(f'Arc @{off} -> {ru}')

n = 0
pdata = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
for num in ('1', '2', '3', '6'):
    e = ('-%s recoil from each weapon, and immunity to knockback.' % num).encode('ascii')
    r = 'Отдача каждого ствола -%s, иммунитет к отбросу.' % num
    rc = G.encode(r)
    assert len(rc) <= len(e), (r, len(rc), len(e))
    rp = rc + b' ' * (len(e) - len(rc))
    i = pdata.find(e)
    while i >= 0:
        pdata[i:i+len(e)] = rp
        n += 1
        i = pdata.find(e, i + 1)
print(f'recoil summary patched: {n} occ')
assert n == 35, n

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe33.exe').write_bytes(bytes(data))
gz = gzip.compress(bytes(pdata), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_probe33.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(pdata)
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
print('particles hash', hashlib.sha256(gz).hexdigest().upper()[:12], 'installed')
