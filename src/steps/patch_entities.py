"""Phase2B: translate entity names + missing projectile names.
- Entities: names from entity.bin scan; patch particles.bin (len+name all
  occurrences) and entity.bin (len+name occurrences).
- Projectiles: item.bin candidates without particles pairs; patch particles
  len+name occurrences (all copies, consistent).
Same-length in-place, space padded (CM-RU1).
"""
import gzip, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G
import translations as T

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

# entity word additions
EXTRA = {
 'Transporter': ('ТРАНСПОРТЁР', 'ТРАНСП.'), 'Conveyor': ('КОНВЕЙЕР', 'КОНВ.'),
 'Freighter': ('ГРУЗОВИК', 'ГРУЗОВ.'), 'Access': ('ДОСТУПА', 'ДОСТУП.'),
 'Guard': ('СТРАЖ', 'СТРАЖ.'), 'Antisys': ('АНТИСИС', 'АНТИС.'),
 'Army': ('АРМИИ', 'АРМ.'), 'Gladiator': ('ГЛАДИАТОР', 'ГЛАДИАТ.'),
 'Beast': ('ЗВЕРЬ', 'ЗВЕРЬ.'), 'Colossus': ('КОЛОСС', 'КОЛОСС.'),
 'Blast': ('ВЗРЫВНАЯ', 'ВЗРЫВ.'), 'Bullet': ('ПУЛЕВАЯ', 'ПУЛ.'),
 'Turret': ('ТУРЕЛЬ', 'ТУР.'), 'Slicer': ('РЕЗАК', 'РЕЗ.'),
 'CRUSHER': ('КРУШИТЕЛЬ', 'КРУШИТ.'), 'Crusher': ('КРУШИТЕЛЬ', 'КРУШИТ.'),
 'Analyst': ('АНАЛИТИК', 'АНАЛИТ.'), 'Expert': ('ЭКСПЕРТ', 'ЭКСП.'),
 'Knight': ('РЫЦАРЬ', 'РЫЦАРЬ.'), 'Wyrm': ('ВИРМ', 'ВИРМ.'),
 'Programmer': ('ПРОГРАММИСТ', 'ПРОГРАММ.'), 'Grenadier': ('ГРЕНАДЁР', 'ГРЕНАД.'),
 'Destroyer': ('РАЗРУШИТЕЛЬ', 'РАЗРУШ.'), 'Annihilator': ('АННИГИЛЯТОР', 'АННИГИЛ.'),
 'Miner': ('ШАХТЁР', 'ШАХТ.'), 'Excavator': ('ЭКСКАВАТОР', 'ЭКСКАВ.'),
 'Worker': ('РАБОЧИЙ', 'РАБОТЧ.'), 'Laborer': ('РАБОТНИК', 'РАБОТН.'),
 'Hauler': ('ТЯГАЧ', 'ТЯГАЧ.'), 'Carrier': ('НОСИТЕЛЬ', 'НОСИТ.'),
 'Scout': ('РАЗВЕДЧИК', 'РАЗВЕДЧ.'), 'Sentry': ('СТРАЖ', 'СТРАЖ.'),
 'Watcher': ('НАБЛЮДАТЕЛЬ', 'НАБЛЮД.'), 'Hunter': ('ОХОТНИК', 'ОХОТН.'),
 'Stalker': ('СТАЛКЕР', 'СТАЛК.'), 'Lurker': ('ТАЯЩИЙСЯ', 'ТАЯЩ.'),
 'Warden': ('НАДЗИРАТЕЛЬ', 'НАДЗИР.'), 'Keeper': ('ХРАНИТЕЛЬ', 'ХРАН.'),
 'Ravager': ('РАЗОРИТЕЛЬ', 'РАЗОР.'), 'Reaper': ('ЖНЕЦ', 'ЖНЕЦ.'),
 'Brute': ('ГРОМИЛА', 'ГРОМИЛ.'), 'Bulwark': ('БАСТИОН', 'БАСТИОН.'),
 'Sentinel': ('СТРАЖНИК', 'СТРАЖН.'), 'Guardian': ('СТРАЖ', 'СТРАЖ.'),
 'Paladin': ('ПАЛАДИН', 'ПАЛАД.'), 'Champion': ('ЧЕМПИОН', 'ЧЕМП.'),
 'Centurion': ('ЦЕНТУРИОН', 'ЦЕНТУР.'), 'Legionary': ('ЛЕГИОНЕР', 'ЛЕГИОН.'),
 'Trooper': ('ШТУРМОВИК', 'ШТУРМ.'), 'Marauder': ('МАРОДЁР', 'МАРОД.'),
 'Raider': ('РЕЙДЕР', 'РЕЙД.'), 'Bandit': ('БАНДИТ', 'БАНДИТ.'),
 'Outlaw': ('БЕГЛЕЦ', 'БЕГЛ.'), 'Renegade': ('РЕНЕГАТ', 'РЕНЕГ.'),
 'Defector': ('ПЕРЕБЕЖЧИК', 'ПЕРЕБЕЖ.'), 'Traitor': ('ПРЕДАТЕЛЬ', 'ПРЕД.'),
 'Drone': ('ДРОН', 'ДРОН.'), 'Bot': ('БОТ', 'БОТ.'),
 'Unit': ('БЛОК', 'БЛОК.'), 'Model': ('МОДЕЛЬ', 'МОДЕЛЬ.'),
 'Prototype': ('ПРОТОТИП', 'ПРОТОТ.'), 'Overlord': ('ПОВЕЛИТЕЛЬ', 'ПОВЕЛ.'),
 'Warlord': ('ВОЖДЬ', 'ВОЖДЬ.'), 'Architect': ('АРХИТЕКТОР', 'АРХИТ.'),
 'Program': ('ПРОГРАММА', 'ПРОГР.'), 'Virus': ('ВИРУС', 'ВИРУС.'),
 'Daemon': ('ДЕМОН', 'ДЕМОН.'), 'Specter': ('ПРИЗРАК', 'ПРИЗР.'),
 'Phantom': ('ФАНТОМ', 'ФАНТ.'), 'Wraith': ('ПРИЗРАК', 'ПРИЗР.'),
 'Shade': ('ТЕНЬ', 'ТЕНЬ.'), 'Revenant': ('РЕВЕНАНТ', 'РЕВЕН.'),
 'Golem': ('ГОЛЕМ', 'ГОЛЕМ.'), 'Titan': ('ТИТАН', 'ТИТАН.'),
 'Juggernaut': ('ДЖАГГЕРНАУТ', 'ДЖАГГЕРН.'), 'Behemoth': ('БЕГЕМОТ', 'БЕГЕМ.'),
 'Leviathan': ('ЛЕВИАФАН', 'ЛЕВИАФ.'), 'Kraken': ('КРАКЕН', 'КРАКЕН.'),
 'Hydra': ('ГИДРА', 'ГИДРА.'), 'Chimera': ('ХИМЕРА', 'ХИМЕР.'),
 'Manticore': ('МАНТИКОРА', 'МАНТИК.'),
}
T.WORD.update(EXTRA)

T.WORD['Slug'] = ('СНАРЯД', 'СНАР.')

OVR = {
 'Access Guard': 'ДОСТУП СТРАЖ',
 'Blast Slug': 'ВЗРЫВ.СНАР',
 'Data Miner': 'ДАН.ШАХТЁР',
 'Gamma Bomb': 'ГАММ.БОМБА',
 'HV Slug': 'HV.СНАР',
 'HV-EM Slug': 'HV-EM СНАР',
 'Shock Bomb': 'УДАР.БОМБА',
 'Siege Slug': 'ОСАДН.СНАР',
 'Surveybot 24': 'ОБЗОР.БОТ.24',
 'Tesla Bomb': 'ТЕСЛ.БОМБА',
 'W-16 Scout': 'W-16 СКАУТ',
 'Z-bomb': 'З-БОМБ',
 'Target Drone': 'ДРОН-ЦЕЛЬ',
 'Rocket': 'РАКЕТА',
 'Slug': 'СЛЭГ',
 'Beam': 'ЛУЧ',
 'Smartbomb': 'УМБОМБА',
 'Mace': 'МЭЙС',
 'Maul': 'МАУЛ',
 'Axe': 'ТОП',
}
T.OVERRIDES.update(OVR)

def translate(name):
    return T.translate(name)

def enc_fit(en, ru):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (en, ru)
    return enc + b' ' * (len(eb) - len(enc))

# ---- collect entity names from entity.bin (naive scan, same as analysis) ----
dec = gzip.decompress((BACKUP / 'entity.bin').read_bytes())
ents = set()
i = 0
while i < len(dec) - 4:
    ln = int.from_bytes(dec[i:i+4], 'little')
    if 3 <= ln <= 48 and i+4+ln <= len(dec):
        s = dec[i+4:i+4+ln]
        if all(32 <= b < 127 for b in s):
            txt = s.decode()
            if any(c.isalpha() for c in txt) and (' ' in txt or txt.endswith('Drone')):
                ents.add(txt)
    i += 1
ents = sorted(ents)
print(f'entity candidates: {len(ents)}')

# ---- missing projectiles: item candidates without particles pair ----
item_cands = set((SRC / 'data' / 'item_names_candidate.txt').read_text(encoding='utf-8').splitlines())
pairs_have = set()
for line in (SRC / 'data' / 'particles_pairs.txt').read_text(encoding='utf-8').splitlines():
    pairs_have.add(line.split('\t', 2)[2])
missing = sorted(n for n in item_cands if n not in pairs_have)
print(f'projectile/problem names: {len(missing)}')

names = sorted(set(ents) | set(missing))
translations = {}
overflow = []
for n in names:
    ru, fits, lvl = translate(n)
    translations[n] = ru
    if not fits:
        overflow.append((n, ru))
print(f'translated {len(translations)}, overflow {len(overflow)}')
for o in overflow:
    print(' OVERFLOW', o)

# ---- patch particles.bin: all len+name occurrences ----
pdata = bytearray(gzip.decompress((BACKUP / 'particles.bin').read_bytes()))
# NOTE: start from phase2 particles (items already RU) to keep item patches.
pdata = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
tot = 0
rep = []
for en, ru in translations.items():
    if not translate(en)[1]:
        continue
    nb = en.encode('ascii')
    pat = len(nb).to_bytes(4, 'little') + nb
    padded = enc_fit(en, ru)
    hits = []
    i = pdata.find(pat)
    while i >= 0:
        hits.append(i)
        i = pdata.find(pat, i + 1)
    if hits:
        for h in hits:
            pdata[h+4:h+4+len(nb)] = padded
        tot += len(hits)
        rep.append((en, len(hits)))
    else:
        rep.append((en, 0))
gz = gzip.compress(bytes(pdata), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_phase2.bin').write_bytes(gz)
print(f'particles occurrences patched: {tot}')
print('zero-hit:', [e for e, c in rep if c == 0][:20])

# ---- patch entity.bin ----
edata = bytearray(gzip.decompress((BACKUP / 'entity.bin').read_bytes()))
tot2 = 0
for en in ents:
    if en not in translations or not translate(en)[1]:
        continue
    ru = translations[en]
    nb = en.encode('ascii')
    pat = len(nb).to_bytes(4, 'little') + nb
    padded = enc_fit(en, ru)
    i = edata.find(pat)
    while i >= 0:
        edata[i+4:i+4+len(nb)] = padded
        tot2 += 1
        i = edata.find(pat, i + 1)
egz = gzip.compress(bytes(edata), compresslevel=9, mtime=0)
(GAME / 'data' / 'entity.bin').write_bytes(egz)
(WORK / 'entity_ru.bin').write_bytes(egz)
print(f'entity.bin occurrences patched: {tot2}')
(WORK / 'translations_entities.tsv').write_text(
    '\n'.join(f'{k}\t{v}' for k, v in sorted(translations.items())), encoding='utf-8')
print('wrote translations_entities.tsv')
