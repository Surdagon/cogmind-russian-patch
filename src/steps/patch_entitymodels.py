"""Phase4: bot model names in particles model records (~12.4M region).
Designation+class names (T-07 Excavator etc.) used for [name] log substitution
and scan labels; missed by patch_entities (sourced from entity.bin).
Explicit RU overrides (fit-checked), same-length in-place on current particles.
"""
import gzip, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

MODEL = {
'A-00 Architect': 'A-00 АРХИТЕКТ.',
'B-36 Bruiser': 'B-36 ГРОМИЛА',
'B-60 Warrior': 'B-60 ВОИН',
'B-69 Cerberus': 'B-69 ЦЕРБЕР',
'B-74 Champion': 'B-74 ЧЕМПИОН',
'B-90 Cyclops': 'B-90 ЦИКЛОП',
'C-35 Scientist': 'C-35 УЧЁНЫЙ',
'C-45 Inventor': 'C-45 ИЗОБРЕТ.',
'C-57 Dissector': 'C-57 РЕЗАК',
'D-20 Stockpiler': 'D-20 ЗАПАСОВЩИК',
'G-30 Squaddie': 'G-30 РЯДОВОЙ',
'G-34 Mercenary': 'G-34 НАЁМНИК',
'G-47 Trooper': 'G-47 БОЕЦ',
'G-50 Soldier': 'G-50 СОЛДАТ',
'G-67 Veteran': 'G-67 ВЕТЕРАН',
'G-73 Enforcer': 'G-73 КАРАТЕЛЬ',
'H-44 Whirlwind': 'H-44 ВИХРЬ',
'H-50 Prospector': 'H-50 СТАРАТЕЛЬ',
'H-55 Commando': 'H-55 КОМАНДОС',
'H-61 Shepherd': 'H-61 ПАСТУХ',
'H-71 Marshal': 'H-71 МАРШАЛ',
'H-77 Assassin': 'H-77 АСАССИН',
'H-81 Overseer': 'H-81 НАДЗОР',
'I-47 Archangel': 'I-47 АРХАНГЕЛ',
'L-01 Lifeworm': 'L-01 ЧЕРВЬ',
'L-11 Stabber': 'L-11 КОЛЬЩИК',
'L-21 Spearman': 'L-21 КОПЕЙЩИК',
'L-41 Fighter': 'L-41 БОЕЦ',
'L-61 Swordsman': 'L-61 МЕЧЕНОСЕЦ',
'M-13 Machinist': 'M-13 МАШИНИСТ',
'M-14 Sweeper': 'M-14 МЕТЁЛКА',
'M-30 Cleanser': 'M-30 УБОРЩИК',
'M-36 Artificer': 'M-36 РЕМЕСЛ.',
'N-01 Spotter': 'N-01 ОКО',
'N-04 Retriever': 'N-04 ДОБЫТЧИК',
'O-16 Technician': 'O-16 ТЕХНИК',
'O-24 Administrator': 'O-24 АДМИНИСТРАТОР',
'R-06 Scavenger': 'R-06 МУСОРЩИК',
'T-05 Blastbot': 'T-05 ВЗРЫВНИК',
'T-07 Excavator': 'T-07 ЭКСКАВАТ.',
'T-20 Terraformer': 'T-20 ТЕРРАФОРМЕР',
'U-03 Stacker': 'U-03 СТАКЕР',
'U-05 Engineer': 'U-05 ИНЖЕНЕР',
'W-25 Informer': 'W-25 СТУКАЧ',
'X-57 Shotgunner': 'X-57 ДРОБОВИК',
'X-62 Marksman': 'X-62 СНАЙПЕР',
'X-67 Chaingunner': 'X-67 ПУЛЕМЁТЧИК',
'X-82 Rainmaker': 'X-82 ДОЖДЕВИК',
'X-87 Electro': 'X-87 ЭЛЕКТРО',
'Y-36 Patrolman': 'Y-36 ПАТРУЛЬ',
'Y-45 Defender': 'Y-45 ЗАЩИТНИК',
'Y-58 Custodian': 'Y-58 ХРАНИТЕЛЬ',
'Assault Drone': 'ШТУРМ. ДРОН.',
'Combat Drone': 'БОЕВОЙ ДРОН',
'Hacking Drone': 'ХАК. ДРОН.',
'Master Drone': 'МАСТЕР ДРОН',
'Minesniffer Drone': 'МИНОИСКАТЕЛЬ ДРОН',
'Stealth Drone': 'СКРЫТН. ДРОН.',
'Master Thief': 'МАСТЕР ВОР',
'Matter Neutralizer': 'МАТЕР. НЕЙТР.',
'Stasis Generator': 'СТАЗИС ГЕНЕРАТОР',
'Hvy. Proton Missile Launcher': 'ТЯЖ. ПРОТ. РАК. ПУСК.',
'Zio. Laser-M': 'ЛАЗЕР-СР.',
'Autobeam Turret': 'АВТОЛУЧ-ТУРЕЛЬ',
'Cannibalization Unit': 'БЛОК КАННИБАЛИЗМА',
'Enhanced Demolisher': 'УСИЛ. РАЗРУШИТЕЛЬ',
'Enhanced Grunt': 'УСИЛ. БОЕЦ',
'Enhanced Programmer': 'УСИЛ. ПРОГРАММИСТ',
'Enhanced Q-Series': 'УСИЛЕННАЯ Q-СЕРИЯ',
'Greater Item Mimic': 'БОЛЬШОЙ МИМИК',
'Infernogeddon Engine': 'ИНФЕРНОГЕДДОН ДВИГ.',
"MC's Hammer Of Justice": "MC: МОЛОТ ПРАВОСУДИЯ",
'Mutated Botcube': 'МУТ. БОТКУБ',
'Protovariant D': 'ПРОТОВАРИАНТ D',
'Protovariant G': 'ПРОТОВАРИАНТ G',
'Protovariant H': 'ПРОТОВАРИАНТ H',
'Protovariant L': 'ПРОТОВАРИАНТ L',
'Protovariant P': 'ПРОТОВАРИАНТ P',
'Protovariant X': 'ПРОТОВАРИАНТ X',
'Protovariant Y': 'ПРОТОВАРИАНТ Y',
'I like to move it': 'ЛЮБЛЮ ДВИГАТЬСЯ',
'Omega Cannon in disguise': 'ОМЕГА-ПУШКА В МАСКИРОВКЕ',
"Engineers don't stand a chance": 'ИНЖЕНЕРАМ НЕ УСТОЯТЬ',
'X0-1V1 works in mysterious ways': 'X0-1V1 ТВОРИТ ТАЙНЫ',
}

data = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
patched = 0
missing = []
overflow = []
for en, ru in MODEL.items():
    eb = en.encode('ascii')
    enc = G.encode(ru)
    if len(enc) > len(eb):
        overflow.append((en, ru, len(eb), len(enc)))
        continue
    pat = len(eb).to_bytes(4, 'little') + eb
    padded = enc + b' ' * (len(eb) - len(enc))
    hits = []
    i = data.find(pat)
    while i >= 0:
        hits.append(i)
        i = data.find(pat, i + 1)
    if not hits:
        missing.append(en)
        continue
    for h in hits:
        data[h+4:h+4+len(eb)] = padded
        patched += 1

print(f'model entries: {len(MODEL)}, occurrences patched: {patched}')
print('missing:', missing)
print('overflow:', overflow)

gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_models.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(data)
print('particles.bin installed', len(gz))
