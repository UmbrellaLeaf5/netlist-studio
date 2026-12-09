# Netlist Studio

Netlist Studio — проект для работы с иерархическими нетлистами электрических и логических схем. Нетлист описывает блоки, экземпляры подсхем и примитивов, их пины и соединяющие их цепи независимо от графического изображения схемы.

По [техническому заданию](docs/technical-requirements.md) проект включает три компонента:

- **Оболочку** с графическим интерфейсом для запуска остальных компонентов.
- **Редактор** для создания схем, сохранения нетлиста, графического представления и истории изменений.
- **Чекер** — консольную программу для поиска ошибок в нетлисте.

Целевые платформы — Windows и Linux. Формат нетлиста и интерфейсы компонентов описаны в [документе по архитектуре](docs/interfaces.md).

## Текущее состояние

Проект находится в разработке. Код распределён между следующими частями:

| Компонент | Реализация |
| --- | --- |
| Ядро (`src/core/`) | Принятая модель, протоколы чтения, диагностики, разбор и сериализация нетлиста, обход иерархии. |
| Чекер (`src/checker/`) | Черновик для проверок, проверки синтаксиса, иерархии, циклов, подсхем, пинов и цепей, код консольного интерфейса. |
| Редактор (`src/editor/`) | Холст схемы, список блоков, панель инструментов, главное окно, управление файлами, автосохранение и история Undo/Redo. |
| Оболочка (`src/shell/`) | Главное окно, параметры запуска чекера, настройки и запуск отдельных процессов. |

Все три программы запускаются из исходников и собираются в исполняемые файлы для Windows и Linux. Корневой `main.py` запускает оболочку: `uv run main.py` открывает её главное окно.

## Установка

Установите Python и [uv](https://docs.astral.sh/uv/getting-started/installation/). Для разработки ориентируйтесь на Python 3.11 или новее, как указано в архитектурном документе.

В корневой папке клонированного репозитория выполните:

```bash
uv sync --locked
```

`uv` создаст виртуальное окружение `.venv` и установит зависимости из `uv.lock`. Активировать окружение вручную не требуется: команды с префиксом `uv run` используют его автоматически.

Для тестов и сборки нужны группы зависимостей `dev` (pytest, pytest-qt) и `build` (PyInstaller):

```bash
uv sync --locked --group dev --group build
```

## Запуск программ

Из корня репозитория:

```bash
uv run main.py                                # оболочка (то же, что python -m src.shell)
uv run python -m src.editor [ФАЙЛ.net]        # редактор
uv run python -m src.checker ФАЙЛ.net [опции] # чекер, список опций: --help
```

Оболочка по умолчанию открывает встроенный редактор, чтобы при выходе предложить сохранить правки. Редактор можно запустить и самостоятельно. Чекер работает отдельным процессом: `python -m src.checker` из исходников или соседний `netlist-checker` в сборке.

## Тесты

Тесты делятся на два вида:

- **юнит-тесты** в `tests/core`, `tests/checker`, `tests/editor`, `tests/shell` проверяют модули по отдельности;
- **эталонные тесты** командной строки в `tests/golden` запускают программу так же, как пользователь, и сравнивают её вывод с файлом `expected.out`. Устройство теста описано в [tests/golden/README.md](tests/golden/README.md).

Все тесты одной командой, вместе с подготовкой окружения:

```bash
sh test.sh        # Linux
test.bat          # Windows
```

Скрипт выполняет `uv sync --locked --group dev` (если uv не установлен — создаёт окружение через `python -m venv` и ставит пакеты через pip) и затем `python -m pytest`. Параметры передаются pytest: `sh test.sh -q tests/core`. Окна Qt не открываются: по умолчанию задаётся `QT_QPA_PLATFORM=offscreen`.

Эталонные тесты можно запускать отдельно:

```bash
uv run python tests/golden/run_golden.py              # все
uv run python tests/golden/run_golden.py checker/pin_ # имя содержит подстроку
```

## Сборка

Сборка делает из трёх программ исполняемые файлы, которым не нужен установленный Python:

```bash
sh build.sh       # Linux
build.bat         # Windows
```

Скрипт по очереди: готовит окружение с группами `dev` и `build`, прогоняет все тесты, собирает программы PyInstaller по `packaging/netlist-studio.spec` и прогоняет эталонные тесты чекера на собранном файле. При первой ошибке он останавливается с ненулевым кодом выхода. Результат:

```text
dist/netlist-studio/
  netlist-shell      # оболочка
  netlist-editor     # редактор
  netlist-checker    # чекер
  _internal/         # общие зависимости: Python, PySide6, Qt
```

В Windows к именам добавляется `.exe`. Копируйте папку `dist/netlist-studio/` целиком: оболочка ищет чекер рядом с собой, а все программы используют общие зависимости из `_internal/`. Собирать нужно на той системе, для которой предназначена сборка: Windows-версия собирается в Windows.

Собранный чекер проверяется теми же эталонными тестами:

```bash
uv run python tests/golden/run_golden.py --checker dist/netlist-studio/netlist-checker checker/
```

Скрипты `build.*` и `test.*` используют окружение `.venv`. Другую папку можно задать переменной `UV_PROJECT_ENVIRONMENT`, её понимает и uv. Без uv версии пакетов берутся из `pyproject.toml`, а не из `uv.lock`, поэтому могут оказаться новее.

## Пример работы с моделью

Запустите интерпретатор в корне проекта:

```bash
uv run python
```

В интерактивном сеансе можно создать блок с двумя цепями, подключить экземпляр примитива и получить текстовый нетлист:

```python
from src.core.model import InstanceKind, Netlist
from src.core.serializer import NetlistSerializer

model = Netlist()
model.add_primitive("diode", ["anode", "cathode"])

main = model.add_block("main")
main.add_net("signal")
main.add_net("return_net")
main.add_pin("input", "signal")
main.add_pin("output", "return_net")

diode = main.add_instance("d1", InstanceKind.PRIM, "diode")
diode.add_pin("anode", "signal")
diode.add_pin("cathode", "return_net")

print(NetlistSerializer().serialize(model))
```

В результате будет напечатан текст с объявлениями `primitive diode`, `block main`, `net signal`, `net return_net`, строкой `inst d1 prim diode` и подключениями пинов. Классы модели проверяют структурные ограничения, например уникальность имён и существование цепи перед подключением пина. Формат `.net` и правила проверок подробно описаны в [документации по интерфейсам](docs/interfaces.md).

## Структура репозитория

```text
src/
  core/
    model.py         # публичная точка импорта ядра
    netlist.py       # контейнер определений и принятие состояния
    entities.py      # блоки, экземпляры, пины, цепи и примитивы
    views.py         # протоколы чтения модели и черновиков
    diagnostics.py   # общие типы и диагностики
    errors.py        # ошибки структурных операций
    parser.py        # разбор текста нетлиста
    serializer.py    # текстовое представление нетлиста
    hierarchy.py     # обход иерархии
  checker/
    checker_parser.py  cli.py  model_utils.py
    syntax_check.py  hierarchy_check.py  cycle_check.py
    subcircuit_check.py  pin_check.py  net_check.py
  editor/
    main_window.py  canvas.py  block_list.py  tool_palette.py
    file_manager.py  undo_stack.py  autosave.py
  shell/
    main_window.py  checker_dialog.py  settings.py  process_runner.py
docs/
  technical-requirements.md
  technical-requirements.pdf
  interfaces.md
  images/
  tests_advices/
tests/
  core/               # тесты ядра
  checker/            # тесты чекера
  editor/             # тесты редактора
  shell/              # тесты оболочки
  golden/             # эталонные тесты командной строки, run_golden.py
packaging/
  netlist-studio.spec # сборка трёх программ PyInstaller
  netlist_shell.py  netlist_editor.py  netlist_checker.py  # точки входа сборки
  requirements.py     # пакеты из pyproject.toml для установки без uv
main.py               # запуск оболочки
build.sh  build.bat   # тесты и сборка в dist/netlist-studio/
test.sh   test.bat    # все тесты без сборки
```

Новые зависимости добавляются командой `uv add <пакет>`, удаляются через `uv remove <пакет>`: эти команды обновляют `pyproject.toml` и `uv.lock`.

## Документация

- [Техническое задание в Markdown](docs/technical-requirements.md).
- [Исходное техническое задание в PDF](docs/technical-requirements.pdf).
- [Формат нетлиста, архитектура и интерфейсы модулей](docs/interfaces.md).
