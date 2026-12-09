"""Phase3A-1: more HUD literals (Warning/Alert/Time/Loc/SCAN/EVASION/legend)."""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
data = bytearray(EXE.read_bytes())
print('base hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old!r} -> {ru!r}')

patch_at(8393728, b' Alert ', ' СИГНАЛ', 'Alert')
patch_at(8393736, b' Warning ', ' ВАРНИНГ ', 'Warning')
patch_at(8394940, b' Time: ', 'ВРЕМЯ: ', 'Time')
patch_at(8395000, b'Loc: ', 'ЛОК: ', 'Loc')
patch_at(8395016, b'Loc: -', 'ЛОК: -', 'Loc-')
patch_at(8395436, b'/ S C A N /', '/ СКАН /', 'SCAN title')
patch_at(8395856, b'[1 - Hostile]  [3 - Parts]', '[1 - ВРАГ] [3 - ЧАСТИ]', 'legend1')
patch_at(8395884, b'[2 - Friendly] [4 - Exits]', '[2 - СОЮЗ] [4 - ВЫХОДЫ]', 'legend2')
patch_at(8395912, b'/ E V A S I O N /', '/ УКЛОНЕНИЕ /', 'EVASION title1')
patch_at(8396240, b'/ E V A S I O N /', '/ УКЛОНЕНИЕ /', 'EVASION title2')

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe22.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
