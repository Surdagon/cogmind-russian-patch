"""Phase8c: trait effect fragments + Effect header + unidentified-item
texts + critical-effect names + arc names, on probe29 exe.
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
    if isinstance(old, str):
        old = old.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old[:44]!r} -> {ru[:44]!r}')

def patch_search(en, ru, label, min_count=1):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (label, ru, len(enc), len(eb))
    hits = []
    i = data.find(eb)
    while i >= 0:
        hits.append(i)
        i = data.find(eb, i + 1)
    assert len(hits) >= min_count, (label, len(hits))
    for h in hits:
        data[h:h+len(eb)] = enc + b' ' * (len(eb) - len(enc))
    print(f'{label}: {len(hits)} occ -> {ru!r}')
    return len(hits)

# trait fragments (Processor accuracy, Treads crush, recoil)
patch_search('Increases non-melee weapon accuracy by ', 'Точность дальн. оружия +', 'fxAcc', 3)
patch_at(8250816, b'% chance to crush robots when ramming them. Cannot crush targets of large or greater size, or those with more than ',
         '% шанс раздавить робота тараном. Нельзя крупных и с ядром больше ', 'fxCrush')
patch_at(8250660, b' core integrity.\n <stacks, capped at ', ' ядра.\n <стаки, кап ', 'fxCrush2')
patch_at(8248464, b'Reduces recoil from each weapon in a volley by ', 'Снижает отдачу каждого ствола залпа на ', 'fxRecoil')

# Effect header + unidentified item texts (item DATA cluster tail)
for off, old, ru, lbl in [
    (8403820, b'Effect', 'ЭФФЕКТ', 'dEffect'),
    (8403924, b'Faulty ', 'БРАК. ', 'dFaulty1'),
    (8403936, b'All previously known information about this item was lost from the database.',
     'Вся ранее известная информация об этом предмете потеряна из базы данных.', 'dLostInfo'),
    (8404016, b'This is an unidentified prototype. Attaching it before proper analysis will identify its functions, but also carries the risk of negative side-effects if it is a faulty version.',
     'Это неопознанный прототип. Крепление до анализа выявит его функции, но есть риск негативных побочек у бракованной версии.', 'dUnidentProto'),
    (8404196, b'Faulty ', 'БРАК. ', 'dFaulty2'),
    (8404208, b'This is an unidentified construct. Parse the user to identify its functions.',
     'Это неопознанный конструкт. Разбери пользователя, чтобы выявить функции.', 'dUnidentConstruct'),
    (8404288, b'This is an unidentified alien artifact. Its properties are discovered by attaching it.',
     'Это неопознанный чужой артефакт. Его свойства проявятся при креплении.', 'dUnidentAlien'),
]:
    patch_at(off, old, ru, lbl)

# critical effect names + arc names
for off, old, ru, lbl in [
    (7956688, b'Phase', 'ФАЗА', 'cePhase'),
    (7956696, b'Intensify', 'УСИЛИТЬ', 'ceIntensify'),
    (7956708, b'Sunder', 'РАЗРЫВ', 'ceSunder'),
    (7956716, b'Detonate', 'ДЕТОНАЦ.', 'ceDetonate'),
    (7956728, b'Impale', 'ПРОНЗ.', 'ceImpale'),
    (7956736, b'Sever', 'ОТРЫВ', 'ceSever'),
    (7956744, b'Smash', 'ТРОЩ.', 'ceSmash'),
    (7956752, b'Corrupt', 'ПОВР.', 'ceCorrupt'),
    (7956760, b'Blast', 'ВЗРЫВ', 'ceBlast'),
    (7956768, b'Destroy', 'РАЗРУШ.', 'ceDestroy'),
    (7956776, b'Meltdown', 'РАСПЛАВ', 'ceMeltdown'),
    (7956788, b'Burn', 'ОЖОГ', 'ceBurn'),
    (7956796, b'None', 'НЕТ', 'ceNone'),
    (7956816, b'Wide', 'ШИР.', 'arcWide'),
    (7956824, b'Intermediate', 'СРЕДНЯЯ', 'arcInter'),
    (7956840, b'Narrow', 'УЗКАЯ', 'arcNarrow'),
    (7956848, b'Fine', 'ТОН.', 'arcFine'),
]:
    patch_at(off, old, ru, lbl)

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe30.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
