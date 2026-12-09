# Cogmind — русская локализация (exe-патч)

Полная русская локализация Cogmind (Beta 17.1, билд 260906a) в виде **патчера**:
патч применяется к вашей чистой копии игры с диска — файлы игры в репозиторий
не входят. Всё обратимо одной командой.

## Что переведено

- Интерфейс: HUD (ЯДРО/ЭНЕРГИЯ/МАТЕРИЯ/ТЕМП./ДВИЖЕНИЕ/ВАРНИНГ…), панели, слоты
  (ОРУЖИЕ/УТИЛИТЫ/ДВИГАТЕЛЬ/ЭНЕРГ), экран помощи по ESC целиком, панель DATA
  сущности (ОБЗОР/КЛАСС/ЦЕЛОСТН. ЯДРА…), типы урона, размеры, классы ботов
- Все ~1000 предметов, сущности, снаряды — названия и описания
- Весь лог: 2388 шаблонов сообщений (действия, бой, диалоги компаньонов,
  бродяги, сюжетные линии Цетуса/Сигикс/Оптимуса, события X0-1V1)
- Все 937 реплик диалогов (`dialogue1..6`)
- Шрифты: кириллические глифы дорисованы во все 58 текстовых листов шрифтов
  (кодировка CM-RU1: 1 байт = 1 символ, см. `src/glyphs_ru.py`)

Осталось английским (и почему):

| Что | Почему |
|---|---|
| Заголовки панелей `/ LOG /` и т.д. | это одновременно ключи конфига консолей |
| Вкладки BASIC/ADVANCED/… | производятся от внутренних ID команд; их замена ломает инициализацию меню (проверено бисекцией) |
| Анимация загрузки (SEQUENCE INITIATED…) | рисуется шрифтом CP437, куда глифы не попадают |
| Мануал (manual.txt) | загрузчик мануала вырезает байты ≥128 (проверено) |
| Загрузочные строки SYSTEMS ONLINE… | формат messages.bin не поддался декодированию |
| Таблички Records, часть описаний | следующий батч перевода |

## Установка

Требования: Windows, установленная игра Cogmind Beta 17.1
(билд 260906a, x86). Игру перед патчем нужно закрыть.

**Вариант A — готовый exe (рекомендуется):** скачай
[`cogmind-russian-patch.exe`](https://github.com/Surdagon/cogmind-russian-patch/releases/latest)
со страницы Releases и запусти. Python не нужен: патчер сам найдёт игру
в Steam. Если не нашёл — укажи путь: `--game "G:\SteamLibrary\steamapps\common\Cogmind"`.

**Вариант B — из исходников:**

```powershell
pip install -r requirements.txt
python patch.py --game "G:\SteamLibrary\steamapps\common\Cogmind"
```

Патчер сам найдёт игру в Steam, если путь не указан. Он проверит хэш
`COGMIND.exe`, сделает бэкап оригиналов в `<игра>\cogmind-ru-backup\` и
применит все шаги. Сборка детерминирована: после патча хэши файлов
совпадают с контрольными (`python patch.py --check` покажет статус).

> Первый запуск через титульный экран/новую игру показывает длинную
> (~1–2 мин) анимацию загрузки, во время которой окно может выглядеть
> зависшим — это нормально, она завершится сама.

## Удаление (откат)

```powershell
python patch.py --game "G:\SteamLibrary\steamapps\common\Cogmind" --restore
```

Файлы вернутся в pristine-состояние, сейвы не затрагиваются.

## Скриншоты

![DATA-панель сущности](docs/images/shot_phase6_data.png)
![Экран помощи ESC](docs/images/shot_phase7_help2.png)
![Глифы Б Я б я](docs/images/glyph_preview_BY.png)

## Как это работает

Официально перевод невозможен (терминал ASCII, по заявлению разработчика),
поэтому патч обходит ограничения движка по частям — подробности и журнал
разработки в [MODLOG.md](MODLOG.md):

1. `movsx → movzx` в двух местах exe + хук на построитель charmap:
   байты ≥128 перестают ронять рендер и получают свои глифы
2. Литералы в exe заменяются на кириллицу той же длины (CM-RU1)
3. Данные (items/entities/dialogue/messages) патчатся на месте той же длины
4. Диалоги: CM-RU1, поверх — ROT13 там, где игра его ожидает

---

# Cogmind Russian localization (exe patcher)

Complete Russian localization for Cogmind Beta 17.1 (build 260906a) as an
apply-to-your-own-copy patcher. No game files are included in this repo.

**Option A — ready exe (recommended):** download
[`cogmind-russian-patch.exe`](https://github.com/Surdagon/cogmind-russian-patch/releases/latest)
from Releases and run it. No Python needed; it auto-detects your Steam install.

**Option B — from source:**

```powershell
pip install -r requirements.txt
python patch.py --game "G:\SteamLibrary\steamapps\common\Cogmind"   # install
python patch.py --game "G:\SteamLibrary\steamapps\common\Cogmind" --restore  # uninstall
python patch.py --check                                            # verify hashes
```

Requires Python 3.10+, Pillow, pefile. Close the game before patching.
See [MODLOG.md](MODLOG.md) for the full development journal (in Russian).
