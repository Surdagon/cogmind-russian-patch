"""Phase2C-2: slot header literals (titlecase + spaced tables) on probe20 exe."""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
BASE = WORK / 'COGMIND_probe20.exe'
EXE = GAME / 'COGMIND.exe'

data = bytearray(BASE.read_bytes())
print('base probe20 hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old!r} -> {ru!r}')

# titlecase table 1
patch_at(7953684, b'Weapon', 'ОРУЖИЕ', 'Weapon1')
patch_at(7953692, b'Utility', 'УТИЛИТЫ', 'Utility1')
patch_at(7953700, b'Propulsion', 'ДВИГАТЕЛЬ', 'Propulsion1')
patch_at(7953712, b'Power', 'ЭНЕРГ', 'Power1')
# spaced table (find exact)
for old, ru in [(b'W e a p o n', 'О Р У Ж И Е'), (b'U t i l i t y', 'У Т И Л И Т Ы')]:
    idx = data.find(old)
    assert idx > 0, old
    patch_at(idx, old, ru, f'spaced {old[:3]}')
# plural table
patch_at(7953844, b'Weapons', 'ОРУЖИЕ', 'Weapons')
patch_at(7953852, b'Utilities', 'УТИЛИТЫ', 'Utilities')
patch_at(7953864, b'Propulsion', 'ДВИГАТЕЛЬ', 'Propulsion2')
patch_at(7953876, b'Power', 'ЭНЕРГ', 'Power2')

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe21.exe').write_bytes(bytes(data))
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])
print('slot headers patched')
