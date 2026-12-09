"""Phase15: combat-log fragments (exe clusters @8269xxx, @8280xxx-8281xxx,
@8291xxx) + 'K-01 Serf' entity name in particles. Runs AFTER
patch_effects/probe33 in chain (particles rebuilt from orig by earlier
steps). Exe offsets are stable same-length display literals.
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

def patch_at(off, old, ru, label):
    if isinstance(old, str):
        old = old.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old[:34]!r} -> {ru[:34]!r}')

def patch_range(en, ru, lo, hi, label):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (label, ru, len(enc), len(eb))
    hits = []
    i = data.find(eb, lo, hi)
    while i >= 0:
        hits.append(i)
        i = data.find(eb, i + 1, hi)
    assert hits, (label, en)
    for h in hits:
        data[h:h+len(eb)] = enc + b' ' * (len(eb) - len(enc))
    print(f'{label}: {len(hits)} occ')
    return len(hits)

P = [
    # cluster A: part-damage combat log
    (8269572, b' prevented disruption', ' предотвр. разруш.', 'clPreventDisr'),
    (8269608, b' disabled (Disruption)', ' отключ. (Разруш.)', 'clDisabled'),
    (8269632, b' destroyed', ' уничтожен', 'clDestroyed'),
    (8269656, b' (Crit: ', ' (Крит: ', 'clCrit1'),
    (8269676, b' prevented critical effect', ' предотвращ. крит-эффект', 'clPrevCrit'),
    (8269704, b' damaged: ', ' урон: ', 'clDamaged1'),
    (8269716, b' overflow dmg: ', ' перелив: ', 'clOverflow1'),
    (8269736, b' (Crit: ', ' (Крит: ', 'clCrit2'),
    # cluster B: core damage combat log
    (8280592, b'Core', 'ЯДРО', 'clCore'),
    (8280600, b' core', ' ядра', 'clCore2'),
    (8280612, b' overflow dmg: ', ' перелив: ', 'clOverflow2'),
    (8280628, b' damaged: ', ' урон: ', 'clDamaged2'),
    (8280644, b' (Crit: ', ' (Крит: ', 'clCrit3'),
    (8280700, b' disabled (Disruption)', ' отключ. (Разруш.)', 'clDisabled2'),
    # cluster C: death-cause log fragments
    (8280908, b' blasted off', ' разнесён', 'clBlasted'),
    (8280940, b' disintegrated', ' распался', 'clDisint1'),
    (8280968, b' knocked off', ' отброшен', 'clKnocked'),
    (8281000, b' instant meltdown', ' мгнов. расплав', 'clMeltdown'),
    (8281192, b'Suffered critical hit: ', 'Получен крит: ', 'clSuffCrit'),
    (8281216, b' critical hit: ', ' крит: ', 'clCritHit'),
    (8281244, b' disintegrated', ' распался', 'clDisint2'),
    (8281272, b' severed', ' оторван', 'clSevered1'),
    (8281296, b'core', 'ядро', 'clCore3'),
    (8281308, b' detonated', ' взорвался', 'clDetonated'),
    (8281328, b' disintegrated', ' распался', 'clDisint3'),
    (8281356, b' severed', ' оторван', 'clSevered2'),
    # cluster D: hit/miss combat log
    (8291344, b' Gunslinging -> ', ' Стрельба -> ', 'clGunslinging'),
    (8291364, b'Base Hit%: ', 'Шанс базы: ', 'clBaseHit'),
    (8291400, b' surprise attack', ' внезапн. атака', 'clSurprise'),
    (8291420, b' follow-up', ' повторно', 'clFollowup'),
    (8291432, b' sneak attack', ' исподтишка', 'clSneak'),
    (8291448, b' martial strike', ' удар единобор.', 'clMartial'),
    (8291476, b' Hit', ' ХИТ', 'clHitSpace'),
    (8291488, b'Hit', 'ХИТ', 'clHit'),
    (8291492, b'Miss', 'МИМО', 'clMiss'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

# death-cause prefixes (multiple occurrences in cluster C tail)
patch_range('Destroyed by thrown ', 'Уничтожен броском: ', 8281350, 8281700, 'clDestrThrown')
patch_range('Destroyed by exploding ', 'Уничтожен взрывом: ', 8281350, 8281700, 'clDestrExpl')
patch_range('Destroyed when thrown into another robot', 'Уничтожен броском в робота', 8281350, 8281700, 'clDestrInto')
patch_range('Destroyed by ', 'Уничтожен: ', 8281350, 8281700, 'clDestrBy')

print(f'combatlog exe patches done: {len(P)} + ranges')

# particles: 'K-01 Serf' entity name (len-prefixed occurrences only)
pdata = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
eb = b'K-01 Serf'
enc = G.encode('K-01 СЕРФ')
assert len(enc) <= len(eb)
pat = len(eb).to_bytes(4, 'little') + eb
n = 0
i = pdata.find(pat)
while i >= 0:
    pdata[i+4:i+4+len(eb)] = enc + b' ' * (len(eb) - len(enc))
    n += 1
    i = pdata.find(pat, i + 1)
print(f'K-01 Serf name patched: {n} occ')
assert n == 2, n

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe34.exe').write_bytes(bytes(data))
gz = gzip.compress(bytes(pdata), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_probe34.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(pdata)
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
print('particles hash', hashlib.sha256(gz).hexdigest().upper()[:12], 'installed')
