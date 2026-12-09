"""Phase4: remaining HUD literals on probe23 exe (same-length CM-RU1).
Unused/Unusable slot labels, Avoidance lines, heat level names, HEAT label,
FAST/SLOW speed names, Core propulsion name, negative-stat warnings,
movement modes. All asserted against pristine-current bytes.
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
data = bytearray(EXE.read_bytes())
print('base hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old!r} -> {ru!r}')

# speed names (12-byte cells)
patch_at(8393756, b' FASTx3 ', ' БЫСТx3 ', 'FASTx3')
patch_at(8393768, b' FASTx2 ', ' БЫСТx2 ', 'FASTx2')
patch_at(8393780, b' FAST ', ' БЫСТ ', 'FAST')
patch_at(8393788, b' SLOWx3 ', ' МЕДЛx3 ', 'SLOWx3')
patch_at(8393800, b' SLOWx2 ', ' МЕДЛx2 ', 'SLOWx2')
patch_at(8393812, b' SLOW ', ' МЕДЛ ', 'SLOW')
patch_at(8393820, b'Negative core integrity!', 'ЯДРО: ОТРИЦ. ЦЕЛ!', 'negcore')
patch_at(8393932, b'Core', 'ЯДРО', 'Core')
patch_at(8393940, b'Negative energy!', 'НЕТ ЭНЕРГИИ!', 'negenergy')
patch_at(8394228, b'Negative corruption!', 'ОТРИЦ. ПОВРЕЖД.', 'negcorr')
patch_at(8394300, b' (Immune)', ' ИММУНЕН', 'immune')

# temperature states + label
patch_at(8394368, b'FREEZING', 'МОРОЗН.', 'freezing')
patch_at(8394380, b'FRIGID', 'ХОЛОДН', 'frigid')
patch_at(8394388, b' Heat ', ' ТЕПЛ ', 'heatlabel')
patch_at(7955688, b'Critical', 'КРИТИЧ.', 'tCritical')
patch_at(7955700, b'Danger', 'ОПАСН.', 'tDanger')
patch_at(7955708, b'Warning', 'ВНИМАН.', 'tWarning')
patch_at(7955716, b'Hot', 'ЖАР', 'tHot')
patch_at(7955720, b'Warm', 'ТЕПЛ', 'tWarm')
patch_at(7955728, b'Cool', 'ОХЛ.', 'tCool')

# movement modes
patch_at(8394668, b'Immobile ', 'НЕПОДВ. ', 'immobile')
patch_at(8394740, b'Running ', 'БЕЖИТ ', 'running')
patch_at(8394752, b'Weaving ', 'УВОРОТ ', 'weaving')
patch_at(8394776, b' INTERDICT ', ' ПЕРЕКРЫТ ', 'interdict')

# avoidance panel lines
patch_at(8396220, b'% Avoidance', '% УКЛОНЕНИЕ', 'avoidance')
patch_at(8396312, b'Theoretical Avoidance Rate 40%', 'ТЕОР. УКЛОНЕНИЕ 40%', 'avoidtheor')
patch_at(8396536, b'Modified Avoidance', 'МОД. УКЛОНЕНИЕ', 'avoidmod')

# movement-mode name table (7955k HUD display table, same as heat levels)
patch_at(7955480, b'Core', 'ЯДРО', 'mvCore')
patch_at(7955488, b'Immobile', 'НЕПОДВ.', 'mvImmobile')
patch_at(7955500, b'Flying', 'ПОЛЁТ', 'mvFlying')
patch_at(7955508, b'Hovering', 'ПАРЕНИЕ', 'mvHovering')
patch_at(7955520, b'Rolling', 'КАЧЕНИЕ', 'mvRolling')
patch_at(7955528, b'Walking', 'ШАГАНИЕ', 'mvWalking')
patch_at(7955536, b'Treading', 'ГУСЕНИЧ.', 'mvTreading')

# unused/unusable slot labels
patch_at(8396988, b'Unusable', 'НЕГОДЕН', 'unusable')
patch_at(8397004, b'Unused (', 'ПУСТО (', 'unused(')
patch_at(8397016, b'Unused', 'ПУСТО', 'unused')
patch_at(8398076, b'Unused', 'ПУСТО', 'unused2')

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe24.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
