"""Phase8: Advanced commands descriptions + SCAN legend extras + footer
definitions + Options section headers/labels, on probe26 exe.
Display strings only (8366xxx help cluster region + 8370xxx legend +
816xxxx option labels). Does NOT touch the sorted commands-name table
@8463xxx (caused title hang in phase7) or config-key strings.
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
    print(f'{label} @{off}: {old!r} -> {ru!r}')

P = [
    # section headers (advanced)
    (8367120, b'Movement', 'ДВИЖЕНИЕ', 'secMovement'),
    (8367312, b'Control', 'КОНТР.', 'secControl1'),
    (8367948, b'General', 'ОБЩЕЕ', 'secGeneral'),
    (8368352, b'Control', 'КОНТР.', 'secControl2'),
    (8368492, b'Control', 'КОНТР.', 'secControl3'),
    (8368636, b'Control', 'КОНТР.', 'secControl4'),
    (8368672, b'Control', 'КОНТР.', 'secControl5'),
    (8368728, b'Parts', 'ЧАСТИ', 'secParts'),
    (8369096, b'Visualization', 'ВИЗУАЛИЗ.', 'secViz'),
    (8369240, b'Inventory', 'ИНВЕНТАРЬ', 'secInv'),
    (8369388, b'Control', 'КОНТР.', 'secControl6'),
    (8369464, b'Items', 'ВЕЩИ', 'secItems'),
    # map descriptions
    (8366692, b'Shift Map View (vi requires +Shift', 'Сдвиг карты (vi нужен +Shift', 'advShiftMap'),
    (8366728, b'  outside Mapshift Mode)', '  вне режима MapShift)', 'advShiftMap2'),
    (8366780, b'Center on Self (Repeat Cycles through Drones)', 'Центр на себя (повтор - по дронам)', 'advCenter'),
    (8366828, b'Shift-Move Cursor', 'СДВИГ КУРСОРА', 'advShiftCursor'),
    (8366848, b'Pan Map', 'СДВИГ', 'advPan'),
    (8366872, b'Show Volley Range', 'ПОКАЗ ЗАЛПА', 'advVolley'),
    (8366912, b'Show Orders', 'ПРИКАЗЫ', 'advShowOrders'),
    (8366928, b'Label Hostiles/Friendlies/Parts/Exits', 'Метки врагов/союзников/частей/выходов', 'advLabel'),
    (8366984, b'Highlight Path to Cursor', 'Путь к курсору подсвечен', 'advPath'),
    (8367016, b'Examine (Look) Mode', 'Режим осмотра', 'advExamine'),
    (8367052, b'Zoom Map', 'ЗУМ', 'advZoom'),
    (8367068, b'Map Intel Overlays', 'Наложения карты', 'advOverlays'),
    (8367104, b'Show World Map', 'Мировая карта', 'advWorldMap'),
    # movement/control descriptions
    (8367164, b'Move (Arrows: +Shift/Ctrl for Diagonal)', 'Ход (стрелки: Shift/Ctrl - диаг.)', 'ctlMove'),
    (8367232, b'Run (r/Esc Cancels)', 'Бег (r/Esc отмена)', 'ctlRun'),
    (8367264, b'Up Stairs / To Branch / Trigger/Install Trap', 'Вверх/в ветку/ловушка-взвод', 'ctlStairs'),
    (8367336, b'Wait', 'ЖДИ', 'ctlWait'),
    (8367352, b'Get Item', 'ВЗЯТЬ', 'ctlGetItem'),
    (8367380, b'Get Item and Attach (Repeat if Slots Full)', 'Взять и прикрепить (повтор если полон)', 'ctlGetAttach'),
    (8367432, b'Fire (+Ctrl to Force)', 'Огонь (+Ctrl силой)', 'ctlFire'),
    (8367484, b'Force Melee', 'МЕЛЕ СИЛОЙ', 'ctlMelee'),
    (8367504, b'Status', 'СТАТУС', 'ctlStatus'),
    (8367528, b'Order Ally', 'ПРИКАЗ', 'ctlOrderAlly'),
    (8367564, b'Confirm Order Target', 'ПОДТВЕРДИТЬ ЦЕЛЬ', 'ctlConfirm'),
    (8367600, b'Special Commands', 'СПЕЦКОМАНДЫ', 'ctlSpecial'),
    (8367620, b'Look/Target', 'ЦЕЛЬ/ОБЗОР', 'ctlLook'),
    (8367632, b'Movement Keys', 'КЛАВИШИ ХОДА', 'ctlMoveKeys'),
    (8367648, b'Move Cursor (KB Mode Only)', 'Курсор (только клава)', 'ctlCursor'),
    (8367696, b'Cycle Targets (+Shift Reverses Tab)', 'Цикл целей (+Shift - обратный Tab)', 'ctlCycleT'),
    (8367756, b'Cycle Items (+Shift Reverses Tab)', 'Цикл вещей (+Shift - обратный)', 'ctlCycleI'),
    (8367820, b'Data (Info)', 'ДАННЫЕ', 'ctlData'),
    (8367836, b'Set View Centerpoint (KB Mode Only)', 'Центр вида (только клава)', 'ctlCenterpoint'),
    (8367892, b'Set Guided Weapon Waypoint', 'Точка управляемого оружия', 'ctlWaypoint'),
    (8367924, b'Add/Remove Map Comment', 'Помета на карте +/-', 'ctlComment'),
    (8368104, b'Toggle Keyboard Mode', 'Перекл. клава-режима', 'ctlKbMode'),
    (8368132, b'Toggle ASCII Mode', 'Перекл. ASCII', 'ctlAscii'),
    (8368164, b'Toggle Fullscreen', 'Перекл. фулскрин', 'ctlFullscreen'),
    (8368200, b'Screenshot', 'СКРИНШОТ', 'ctlScreenshot'),
    (8368236, b'Scroll', 'СКРОЛЛ', 'ctlScroll1'),
    (8368252, b'Page Up/Down', 'ВВЕРХ/ВНИЗ', 'ctlPage'),
    (8368292, b'Expand/Shrink', 'РАЗВЕРНУТЬ', 'ctlExpand'),
    (8368336, b'Add Note to Log', 'Заметка в лог', 'ctlNote'),
    (8368372, b'Scroll', 'СКРОЛЛ', 'ctlScroll2'),
    (8368400, b'Info', 'ИНФО', 'ctlInfo1'),
    (8368424, b'Order', 'УКАЗ', 'ctlOrder'),
    (8368452, b'Show Orders', 'ПРИКАЗЫ', 'ctlShowOrders'),
    (8368472, b'Multiconsole Mode', 'МУЛЬТИКОНСОЛЬ', 'ctlMulti1'),
    (8368504, b'Map Intel Mode Toggle', 'РАЗВЕДКА КАРТЫ', 'ctlIntelToggle'),
    (8368540, b'Scroll', 'СКРОЛЛ', 'ctlScroll3'),
    (8368560, b'Toggle Intel', 'РАЗВЕДКА', 'ctlIntel'),
    (8368584, b'Cancel Map Intel Mode', 'Отмена разведки', 'ctlIntelCancel'),
    (8368616, b'Multiconsole Mode', 'МУЛЬТИКОНСОЛЬ', 'ctlMulti2'),
    (8368652, b'Multiconsole Mode', 'МУЛЬТИКОНСОЛЬ', 'ctlMulti3'),
    (8368692, b'Scroll', 'СКРОЛЛ', 'ctlScroll4'),
    (8368708, b'Multiconsole Mode', 'МУЛЬТИКОНСОЛЬ', 'ctlMulti4'),
    # parts descriptions
    (8368752, b'Info', 'ИНФО', 'prtInfo1'),
    (8368776, b'Toggle State', 'СОСТОЯНИЕ', 'prtToggle'),
    (8368812, b'Swap/Reassign', 'МЕНЯТЬ', 'prtSwap'),
    (8368848, b'Inventory Swap/Attach', 'Обмен/крепление', 'prtInvSwap'),
    (8368892, b'Detach', 'СНЯТЬ', 'prtDetach'),
    (8368912, b'Modal Remove/Drop (KB Mode)', 'Убрать/сбросить (клава)', 'prtModal'),
    (8368968, b'Purge All Parts', 'СБРОС ВСЕГО', 'prtPurge'),
    (8368988, b'Cycle Propulsion Mode', 'Цикл режима движения', 'prtCycleProp'),
    (8369016, b'Toggle Utilities w/Upkeep', 'УТИЛИТЫ ВКЛ/ВЫКЛ', 'prtUtil'),
    (8369048, b'Toggle All Weapons', 'ОРУЖИЕ ВКЛ/ВЫКЛ', 'prtWeapons'),
    (8369072, b'Modal Part Management', 'Управление частями', 'prtModalMgmt'),
    (8369116, b'Coverage (Toggle for Vuln.)', 'Покрытие (уязвимость)', 'prtCoverage'),
    (8369148, b'Energy (Toggle for Heat)', 'Энергия (тепло)', 'prtEnergy'),
    (8369180, b'Integrity (Toggle for Mass)', 'Целостность (масса)', 'prtIntegrity'),
    (8369212, b'Info (Toggle for Matter)', 'Инфо (материя)', 'prtInfoMatter'),
    # inventory descriptions
    (8369256, b'Open/Close Inventory', 'ИНВЕНТАРЬ ОТКР/ЗАКР', 'invOpenClose'),
    (8369296, b'Attach', 'КРЕП.', 'invAttach1'),
    (8369304, b'Drag to Parts List', 'Тяни в PARTS', 'invDrag1'),
    (8369324, b'Attach', 'КРЕП.', 'invAttach2'),
    (8369348, b'Info', 'ИНФО', 'invInfo1'),
    (8369380, b'Drop', 'ДРОП', 'invDrop1'),
    (8369408, b'Scroll (+Ctrl for Page)', 'Скролл (+Ctrl - стр.)', 'invScroll'),
    (8369436, b'Type Sort (Repeat Reverses)', 'Сортировка вводом', 'invSort'),
    (8369488, b'Attach', 'КРЕП.', 'invAttach3'),
    (8369496, b'Drag to Parts List', 'Тяни в PARTS', 'invDrag2'),
    (8369516, b'Attach', 'КРЕП.', 'invAttach4'),
    (8369540, b'Info', 'ИНФО', 'invInfo2'),
    (8369572, b'Drop', 'ДРОП', 'invDrop2'),
    (8369600, b'Swap', 'МЕНЯ', 'invSwap'),
    # SCAN legend extras + footer definitions
    (8370040, b'( object data )', '( объект-дан. )', 'legObjData'),
    (8370056, b'( target range, weapons,', '( дальность, оружие,', 'legTarget1'),
    (8370084, b'  time/resource costs )', '  время/ресурсы )', 'legTarget2'),
    (8370108, b'( modified avoidance rate,', '( скоррект. уклонение,', 'legAvoid1'),
    (8370136, b'  hover or \\ to open )', ' наведи \\: открыть )', 'legAvoid2'),
    (8370160, b'Remember to look in other windows for their relevant commands', 'Смотри команды в других окнах', 'legRemember'),
    (8370224, b'KP = Keypad/Numpad', 'KP = Клава/Нумпад', 'footKP'),
    (8370244, b'LMB/CMB/RMB = Left/Center/Right Mouse Button', 'LMB/CMB/RMB = Левая/Сред./Прав. мышь', 'footMouse'),
    (8370292, b'Wheel = Mouse Wheel', 'Wheel = Колесо мыши', 'footWheel'),
    # options section headers
    (8370368, b' General ', ' ОБЩИЕ ', 'optHeadGeneral'),
    (8370380, b' Audio ', ' АУДИО ', 'optHeadAudio'),
    (8370388, b' Interface ', ' ИНТЕРФЕЙС ', 'optHeadInterface'),
    (8370400, b' Behavior ', ' ПОВЕДЕНИЕ', 'optHeadBehavior'),
    (8370412, b' Player ', ' ИГРОК ', 'optHeadPlayer'),
    (8370424, b' Visualization ', ' ВИЗУАЛИЗАЦИЯ ', 'optHeadViz'),
    (8370440, b' Alarms ', ' ТРЕВОГИ', 'optHeadAlarms'),
    # options labels (816xxxx region, exact offsets from search)
    (8155340, b'Screenshake', 'ТРЯСКА', 'optScreenshake'),
    (8155660, b'Corruption Glitches', 'ГРЯЗЬ ПОВРЕЖДЕНИЯ', 'optGlitches'),
    (8155876, b'Floor Gamma', 'ГАММА ПОЛА', 'optGamma'),
    (8155988, b'Color Item Labels', 'ЦВЕТ МЕТОК ВЕЩЕЙ', 'optColorLabels'),
    (8156124, b'Auto-label Items', 'АВТО-МЕТКИ ВЕЩЕЙ', 'optAutoItems'),
    (8156476, b'Auto-label Threats', 'АВТО-МЕТКИ УГРОЗ', 'optAutoThreats'),
    (8156844, b'Combat Indicators', 'ИНДИКАТОРЫ БОЯ', 'optCombatInd'),
    (8158124, b'Hit Chance Delay', 'ЗАДЕРЖКА ШАНСА', 'optHitDelay'),
    (8158220, b'Show Path', 'ВИД ПУТИ', 'optShowPath'),
    (8158820, b'Move Block Duration', 'ДЛИТ. БЛОК. ХОДА', 'optMoveBlock'),
    (8159156, b'Auto-activate Parts', 'АВТОАКТИВ. ЧАСТЕЙ', 'optAutoActivate'),
    (8159316, b'Edge Panning Speed', 'СКОР. КРАЯ КАРТЫ', 'optEdgePan'),
    (8159732, b'Part Autosorting', 'АВТОСОРТ. ЧАСТЕЙ', 'optAutosort'),
    (8160508, b'Combat Log Detail', 'ДЕТАЛЬ ЛОГА БОЯ', 'optCombatLog'),
    (8160796, b'Audio Log', 'АУДИО ЛОГ', 'optAudioLog'),
    (8161052, b'  Locale', '  ЛОКАЛЬ', 'optLocale'),
    (8161284, b'  Props', '  ЗВУКИ', 'optProps'),
    (8161292, b'  Interface', '  ИНТЕРФЕЙС', 'optInterface'),
    (8161540, b'  Game', '  ИГРА', 'optGame'),
    (8161548, b'Log Output', 'ВЫВОД ЛОГА', 'optLogOutput'),
    (8162300, b'Difficulty', 'СЛОЖНОСТЬ', 'optDifficulty'),
    (8162492, b'Tutorial', 'ТУТОРИАЛ', 'optTutorial'),
    (8162644, b'Show Intro', 'ИНТРО', 'optShowIntro'),
    (8162828, b'Fullscreen', 'ФУЛСКРИН', 'optFullscreen'),
    (8164300, b'Borderless Fullscreen', 'БЕЗРАМОЧНЫЙ ЭКРАН', 'optBorderless'),
    (8164324, b'Alert Popups', 'ВСПЛЫТИЯ', 'optAlertPopups'),
    (8164340, b'Core', 'ЯДРО', 'optAlarmCore'),
    (8164348, b'Heat', 'ЖАР', 'optAlarmHeat'),
    (8164356, b'FOV Handling', 'ОБРАБ. FOV', 'optFov'),
    (8164372, b'Motion Trail Duration', 'ДЛИТ. СЛЕДА ДВИЖ.', 'optMotionTrail'),
    (8164396, b'Auto-label on Examine', 'АВТО-МЕТКИ ОСМОТРА', 'optAutoExamine'),
    (8164420, b'Explosion Predictions', 'ПРОГНОЗ ВЗРЫВОВ', 'optExplPred'),
    (8164444, b'Achievements Anywhere', 'ДОСТИЖ. ВЕЗДЕ', 'optAchAny'),
    (8164468, b'Report Errors', 'ОТЧЁТЫ ОШИБОК', 'optReportErr'),
    (8164484, b'News/Updates', 'НОВОСТИ', 'optNews'),
    (8164500, b'Seed', 'СИД', 'optSeed'),
    (8164508, b'Upload Scores', 'ОТПРАВ. РЕЗ.', 'optUpload'),
    (8164524, b'Name', 'ИМЯ', 'optName'),
    (8164532, b'Stop on Threats Only', 'СТОП НА УГРОЗАХ', 'optStopThreats'),
    (8164556, b'Colorblind Adjustment', 'РЕЖИМ ДАЛЬТОНИКА', 'optColorblind'),
    (8164580, b'Keyboard Mode', 'РЕЖИМ КЛАВЫ', 'optKbMode'),
    (8164596, b'Label Supporter Items', 'МЕТКИ ВЕЩЕЙ СУППОРТ.', 'optLabelSupp'),
    (8164620, b'Click Walls to Target', 'КЛИК СТЕНЫ - ЦЕЛЬ', 'optClickWalls'),
    (8164644, b'Block vi-Keys', 'БЛОК VI-КЛАВ.', 'optBlockVi'),
    (8164660, b'Tactical HUD', 'ТАКТ. HUD', 'optTactical'),
    (8164676, b'Master Volume', 'ГРОМКОСТЬ', 'optMasterVol'),
    (8164692, b'Font Set/Size', 'ШРИФТ/РАЗМЕР', 'optFont'),
    (8164708, b'UI Layout', 'СХЕМА UI', 'optUILayout'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'patched {len(P)} literals')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe28.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
