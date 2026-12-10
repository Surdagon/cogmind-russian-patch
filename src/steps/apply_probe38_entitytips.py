"""Phase24: entity/machine DATA tooltips (@8128996-8135472), spaced
CInfo section headers (@8400216-8400660), and trait name/description
fragments (@8276424-8281988) + data-core acquisition messages.
Display strings only; IDs/keys/debug strings in those ranges skipped.
Runs on phase20 exe (after probe37).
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
    print(f'{label} @{off}')

P = [
    # --- spaced section headers + resistance fragments (@8400xxx) ---
    (8400216, b' Special Commands ', ' Особые команды ', 'hdrSpecialCommands'),
    (8400248, b'\\ A N A L Y S I S \\', '\\ А Н А Л И З \\', 'hdrAnalysis'),
    (8400268, b'\\ T R A I T S \\', '\\ Ч Е Р Т Ы \\', 'hdrTraits'),
    (8400284, b'\\ R E S I S T A N C E S \\', '\\ С О П Р О Т И В \\', 'hdrResistances'),
    (8400312, b'\\ I N F O \\', '\\ И Н Ф О \\', 'hdrInfo'),
    (8400480, b'IMMUNE', 'ИММУН.', 'immune'),
    (8400540, b'% dmg>', '% ур.>', 'fragDmg'),
    (8400548, b'% hit, +', '% хит, +', 'fragHit'),
    (8400560, b' <weaknesses identified: +', ' <слабости выявлены: +', 'fragWeaknesses'),
    (8400588, b'\\ D A T A B A S E \\', '\\ Б А З А \\', 'hdrDatabase'),
    (8400608, b'\\ P A R T S \\', '\\ Ч А С Т И \\', 'hdrParts'),
    (8400624, b'\\ R O B O T S \\', '\\ Р О Б О Т Ы \\', 'hdrRobots'),
    (8400640, b'\\ S T U D I E S \\', '\\ И З У Ч. \\', 'hdrStudies'),
    (8400660, b'\\ A N A L Y S E S \\', '\\ А Н А Л И З Ы \\', 'hdrAnalyses'),
    # --- entity/machine DATA tooltips (@8128xxx-8135xxx) ---
    (8128996, b'Immune to transmission jamming.', 'Иммунен к глушению передач.', 'tipJammingImmune'),
    (8129028, b'System completely inaccessible during assimilation process.', 'Система полностью недоступна при ассимиляции.', 'tipAssimilation'),
    (8129088, b'Ability of this potentially explosive machine to avoid being destabilized by a sustained attack, even those that do not penetrate its armor.', 'Способность этой потенциально взрывной машины не дестабилизироваться от долгой атаки, даже без пробития брони.', 'tipExplosiveStab'),
    (8129232, b'Depending on their design, some installations may be more or less likely to be affected by a certain type of damage. Negative resistances represent a weakness, and therefore greater damage from that source. For example, 25% resistance would decrease the damage from an incoming attack of that type by 25%, while -25% would instead increase the damage sustained by 25%.', 'В зависимости от конструкции установки по-разному реагируют на типы урона. Отрицательное сопротивление - слабость: урона больше. Например, 25% сопротивления срезает входящий урон этого типа на 25%, а -25% вместо этого увеличивает получаемый урон на 25%.', 'tipResistances'),
    (8129604, b'Immune to core disruption from electromagnetic sources.', 'Иммунен к ЭМ-разрушению ядра.', 'tipEMImmune'),
    (8129660, b'Percent damage modifier for energy weapon attacks.', 'Процентный модификатор урона энерг. оружия.', 'tipEnergyDmg'),
    (8129712, b"Unauthorized system access is currently suspected, indicating the system's current progress towards discovery of the origin.", 'Подозревается несанкционированный доступ: виден прогресс обнаружения источника.', 'tipUnauth'),
    (8129840, b'This machine has been locked down to prevent unauthorized access.', 'Машина заблокирована от несанкционированного доступа.', 'tipLockdown'),
    (8129908, b'Temporarily offline but in the process of reactivating.', 'Временно оффлайн, идёт реактивация.', 'tipReactivating'),
    (8129964, b'Maximum range at which undiscovered terrain can be scanned.', 'Макс. дальность сканирования неразведанной местности.', 'tipScanRange'),
    (8130024, b'This Garrison Access is waiting for internal defensive forces to be replenished. Using a Signal Interpreter provides the precise number of turns remaining until the Garrison is once again on standby.', 'Этот доступ гарнизона ждёт пополнения обороны. Интерпретатор покажет точное число ходов до готовности.', 'tipGarrisonWait'),
    (8130224, b'This Garrison Access is communicating with additional reinforcements preparing for dispatch. Using a Signal Interpreter provides the precise number of turns remaining until the next dispatch.', 'Этот доступ гарнизона связывается с подкреплением. Интерпретатор покажет число ходов до отправки.', 'tipGarrisonDispatch'),
    (8130416, b'UFD support arriving after the indicated remaining number of turns.', 'Поддержка UFD прибудет через указанное число ходов.', 'tipUFD'),
    (8130484, b'Schematics for parts and robots available for fabrication.', 'Схемы частей и роботов для фабрикации.', 'tipSchematicsFab'),
    (8130544, b'This machine is carrying out previously programmed instructions, to be completed after the indicated remaining number of turns.', 'Машина выполняет запрограммированные инструкции, завершение через указанное число ходов.', 'tipProgrammed'),
    (8130672, b'This machine has been destabilized and will explode after the indicated remaining number of turns.', 'Машина дестабилизирована и взорвётся через указанное число ходов.', 'tipDestabilized'),
    (8130772, b'Robots are divided into classes based on their purpose.', 'Роботы делятся на классы по назначению.', 'tipClasses'),
    (8130840, b'This Fabricator has lost control of its EM imprinting system and will randomly zap nearby robots.', 'Фабрикатор потерял контроль над ЭМ-импринтером и бьёт случайных роботов рядом.', 'tipFabricatorZap'),
    (8130940, b'Visual range at which objects can be detected.', 'Дальность зрения обнаружения объектов.', 'tipVisualRange'),
    (8131000, b'This machine will explode when an 0b10 combat bot passes next to it.', 'Машина взорвётся, когда боевой бот 0b10 пройдёт рядом.', 'tipExplodePass'),
    (8131072, b'Current state of this machine. This message will provide more context for special states.', 'Текущее состояние машины. Здесь будет контекст для особых состояний.', 'tipMachineState1'),
    (8131184, b'Current state of this machine. This message will provide more context for special states.', 'Текущее состояние машины. Здесь будет контекст для особых состояний.', 'tipMachineState2'),
    (8131296, b'Modifier to chance of success for all indirect hacks performed via this machine.', 'Модификатор шанса успеха непрямых взломов через эту машину.', 'tipIndirectHack'),
    (8131380, b'LEADERBOARDS DATABASE', 'БАЗА ЛИДЕРОВ', 'hdrLeaderboards'),
    (8132476, b'AMBIENT MUSIC', 'ФОН. МУЗЫКА', 'hdrMusic'),
    (8135104, b"Amount of concentrated damage required to overcome this object's armor to disable or destroy it. After resistances are factored in, the damage from a single hit must be greater than or equal to this value.", 'Концентрированный урон, нужный чтобы пробить броню объекта и отключить/уничтожить его. С учётом сопротивлений одиночный удар должен быть не меньше этой величины.', 'tipArmorAmount'),
    (8135312, b'Types of additional sub-components required to fabricate this component, if any.', 'Типы доп. подкомпонентов для фабрикации этой части, если есть.', 'tipSubcomponents'),
    (8135472, b'Number of turns required to complete fabrication of this component, at each fabricator tier.', 'Число ходов на фабрикацию этой части на каждом ярусе фабрикатора.', 'tipFabTurns'),
    # --- trait names/descriptions (@8276xxx) ---
    (8276424, b' from pinpointing signals, but gives away its position in the process.', ' от точного определения сигналов, но выдаёт свою позицию.', 'traitJamTail'),
    (8276496, b'): Prevents Sensor Arrays within a range of ', '): Блокирует сенс-массивы в радиусе ', 'traitJamDesc'),
    (8276544, b'Sensor Jamming (', 'Глуш. сенсоров (', 'traitJamName'),
    (8276568, b' core integrity every turn.', ' цел. ядра каждый ход.', 'traitCoreRegenTail'),
    (8276596, b'): Regenerates ', '): Регенер. ', 'traitCoreRegenDesc'),
    (8276612, b'Core Regeneration (', 'Регенерация ядра (', 'traitCoreRegenName'),
    (8276636, b'): All attached parts regenerate ', '): Все части регенерируют ', 'traitPartRegenDesc'),
    (8276672, b' integrity every turn. Also regenerates one missing part every ten turns.', ' целостности/ход. Плюс 1 часть раз в 10 ходов.', 'traitPartRegenTail'),
    (8276748, b'Part Regeneration (', 'Регенер. частей (', 'traitPartRegenName'),
    (8276772, b'% corruption.)', '% поврежд).', 'traitCorrFrag'),
    (8276792, b'. (Cogmind is less susceptible to the effect and only suffers ', '. (Когмайнд менее подвержен эффекту и страдает лишь ', 'traitCorrSuscept'),
    (8276856, b'% corruption in each robot in view and within a range of ', '% повреждения у каждого видимого робота в радиусе ', 'traitCorrDesc'),
    (8276920, b'% chance each turn to cause anywhere from ', '% шанс каждый ход нанести от ', 'traitCorrChance'),
    (8276968, b'Corruption Emission (', 'Эмиссия поврежд. (', 'traitCorrName'),
    (8276996, b'. Also drains an equivalent amount of heat.', '. Также высасывает столько же жара.', 'traitCorrHeat'),
    (8277040, b')] energy from each robot in view and within a range of ', ')] энергии у каждого видимого робота в радиусе ', 'traitEnergyDrainTail'),
    (8277112, b'): Each turn drains [', '): Каждый ход: -[', 'traitEnergyDrainDesc'),
    (8277136, b'Energy Drain (', 'Энергосток (', 'traitEnergyDrainName'),
    (8277160, b'-range] energy to each robot in view and within a range of ', '-радиуса] энергии каждому видимому роботу в радиусе ', 'traitEnergyEmitTail'),
    (8277220, b'): Each turn transfers [', '): Каждый ход: +[', 'traitEnergyEmitDesc'),
    (8277248, b'Energy Emission (', 'Эмиссия энергии (', 'traitEnergyEmitName'),
    (8277276, b')] heat to each robot in view and within a range of ', ')] жара каждому видимому роботу в радиусе ', 'traitHeatEmitTail'),
    (8277344, b'): Each turn transfers [', '): Каждый ход: +[', 'traitHeatEmitDesc'),
    (8277372, b'Heat Emission (', 'Эмиссия жара (', 'traitHeatEmitName'),
    (8277400, b'): Hides this robot from sensors without a Signal Interpreter of at least strength ', '): Прячет робота от сенсоров без сигнального интерпретатора силой от ', 'traitCloakDesc'),
    (8277484, b'Scan Cloak (', 'Скан-щит (', 'traitCloakName'),
    (8277528, b'Self-destructing: Leaves no parts on destruction, unless self-destruct mechanism fails due to system corruption.', 'Самоуничтожение: не оставляет частей при гибели, если механизм не сбоит от повреждения.', 'traitSelfDestruct'),
    # --- data core acquisition + hack routine messages (@8279xxx-8281xxx) ---
    (8279680, b'Acquired data core, extracted access codes <mhack=DEEP_ACCESS_1>, <mhack=DEEP_ACCESS_2>, <mhack=DEEP_ACCESS_3>, <mhack=DEEP_ACCESS_4>.', 'Ядро данных: извлечены коды <mhack=DEEP_ACCESS_1>, <mhack=DEEP_ACCESS_2>, <mhack=DEEP_ACCESS_3>, <mhack=DEEP_ACCESS_4>.', 'dcDeepAccess'),
    (8279856, b'Acquired data core, extracted CY-PHR backdoor node locations to facilitate hacking 0b10 systems (permanent +10%).', 'Получено ядро данных, извлечены узлы CY-PHR для взлома 0b10 (навсегда +10%).', 'dcCyphr'),
    (8279972, b' analyses.', ' анализов.', 'dcAnalysesFrag'),
    (8279984, b' schematics, ', ' схем, ', 'dcSchematicsFrag'),
    (8280000, b'Acquired data core, extracted ', 'Ядро данных: извлечено ', 'dcPrefix'),
    (8280080, b'Acquired data core, extracted ID and sensor data for unrecognized location.', 'Получено ядро данных: ID и сенсоры неопознанного места.', 'dcUnrecognized'),
    (8280216, b'Acquired data core, extracted Singularity Gate Test 138-C access codes.', 'Получено ядро данных: коды доступа к тесту Сингулярности 138-C.', 'dcSingularity'),
    (8280324, b'Acquired data core, extracted unknown sensor trigger ID.', 'Получено ядро данных: неизвестный ID сенс.-триггера.', 'dcTrigger'),
    (8280444, b'Acquired data core, extracted map data and part IDs.', 'Получено ядро данных: данные карты и ID частей.', 'dcMapData'),
    (8280508, b'A note is attached: "With love, from the DCF."', 'Приложена записка: "С любовью, DCF."', 'dcNote'),
    (8281608, b' chain reaction', ' цепная реакция', 'fragChainReaction'),
    (8281624, b'Destroyed self', 'Самоуничтожен', 'destroyedSelf'),
    (8281688, b' via exploding ', ' от взрыва ', 'fragViaExploding'),
    (8281704, b'core destabilizing', 'дестабил. ядра', 'coreDestabilizing'),
    (8281724, b'core entropy', 'энтр. ядра', 'coreEntropy'),
    (8281740, b'Found active disruption routine.', 'Найдена рутина разрушения.', 'foundDisruption'),
    (8281776, b'Initiated network disruption routine.', 'Запущена сетевая рутина разрушения.', 'initiatedDisruption'),
    (8281816, b'Unable to locate active power source.', 'Не найден активный источник энергии.', 'noPowerSource1'),
    (8281856, b'Tweaking power source heat flow.', 'Кручу тепло источника.', 'tweakHeatFlow'),
    (8281892, b'[name] %2 breaks down.', '[name] %2 ломается.', 'breaksDown'),
    (8281916, b'Found active overload routine.', 'Найдена рутина перегрузки.', 'foundOverload'),
    (8281948, b'Unable to locate active power source.', 'Не найден активный источник энергии.', 'noPowerSource2'),
    (8281988, b' to critical', ' к критич.', 'fragToCritical'),
]

for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'entitytips/traits patches done: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe38.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
