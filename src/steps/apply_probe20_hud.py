"""Phase2C: HUD literal patches (same-length CM-RU1) on probe19 exe.
Bars (CHudData region), WARNING array entries, slot headers, INVENTORY, PARTS.
"""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
PROBE19_HASH = '24ECABFD69D63CB04B8FFE1AB0A3075B14965930171DEC5BAC7EAD96DDC061D9'

cur = EXE.read_bytes()
assert hashlib.sha256(cur).hexdigest().upper() == PROBE19_HASH, 'exe not probe19!'
shutil_backup = WORK / 'COGMIND_probe19.exe'
if not shutil_backup.exists():
    shutil_backup.write_bytes(cur)
    print('backed up probe19 exe')
data = bytearray(cur)

def patch_at(off, old, ru_text, label):
    enc = G.encode(ru_text)
    assert len(enc) <= len(old), (label, ru_text, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    padded = enc + b' ' * (len(old) - len(enc))
    data[off:off+len(old)] = padded
    print(f'{label} @{off}: {old!r} -> {ru_text!r} ({padded.hex(" ")})')

def patch_seq(seq_old, seq_new_words, label):
    """seq_old: bytes like b'WEAPON\\x00UTILITY\\x00...'; replace each word same-length."""
    idx = data.find(seq_old)
    count = 0
    while idx >= 0:
        # replace word-by-word
        parts_old = seq_old.split(b'\x00')
        off = idx
        for w_old, w_ru in zip(parts_old, seq_new_words):
            if w_old:
                enc = G.encode(w_ru)
                assert len(enc) <= len(w_old), (label, w_old, w_ru)
                padded = enc + b' ' * (len(w_old) - len(enc))
                assert bytes(data[off:off+len(w_old)]) == w_old
                data[off:off+len(w_old)] = padded
                off += len(w_old) + 1
            else:
                off += 1
        print(f'{label} seq @{idx} patched')
        count += 1
        idx = data.find(seq_old, idx + 1)
    assert count >= 1, label
    return count

# bars
patch_at(8393876, b' CORE   ', ' ЯДРО', 'CORE')
patch_at(8393988, b' ENERGY ', 'ЭНЕРГИЯ', 'ENERGY')
patch_at(8394168, b' MATTER ', 'МАТЕРИЯ', 'MATTER')
patch_at(8394280, b' SYS. CORRUPTION ', 'СИСТ. ПОВРЕЖДЕНИЕ', 'SYS CORRUPTION')
patch_at(8394416, b' TEMP ', 'ТЕМП.', 'TEMP')
patch_at(8394656, b' MOVEMENT: ', 'ДВИЖЕНИЕ:', 'MOVEMENT')

# WARNING array entries (string-start, NUL-terminated)
for off in (7769132, 7917300):
    patch_at(off, b'WARNING', 'ВАРНИНГ', f'WARNING@{off}')

# slot header words (two tables, exact offsets verified)
for off, old, ru in [
    (7997916, b'WEAPON', 'ОРУЖИЕ'), (7997924, b'UTILITY', 'УТИЛИТЫ'),
    (7997932, b'PROPULSION', 'ДВИГАТЕЛЬ'), (7997944, b'POWER', 'ЭНЕРГ'),
    (7953792, b'WEAPON', 'ОРУЖИЕ'), (7953800, b'UTILITY', 'УТИЛИТЫ'),
    (7953808, b'PROPULSION', 'ДВИГАТЕЛЬ'), (7953820, b'POWER', 'ЭНЕРГ'),
]:
    patch_at(off, old, ru, f'slot {old.decode()}@{off}')

# spaced variants
for old, ru in [(b'P r o p u l s i o n', 'Д В И Г А Т Е Л Ь'), (b'P o w e r', 'Э Н Е Р Г')]:
    idx = data.find(old)
    cnt = 0
    while idx >= 0:
        enc = G.encode(ru)
        assert len(enc) <= len(old), (old, ru)
        data[idx:idx+len(old)] = enc + b' ' * (len(old) - len(enc))
        cnt += 1
        idx = data.find(old, idx + 1)
    print(f'spaced {old!r}: {cnt} patched')

# INVENTORY + PARTS database tab
patch_at(8021780, b'INVENTORY', 'ИНВЕНТАРЬ', 'INVENTORY')
patch_at(8400944, b'PARTS', 'ЧАСТИ', 'PARTS tab')

EXE.write_bytes(bytes(data))
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])
(WORK / 'COGMIND_probe20.exe').write_bytes(bytes(data))
print('HUD patches installed')
