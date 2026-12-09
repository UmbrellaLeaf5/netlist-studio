# -*- mode: python ; coding: utf-8 -*-
# Сборка Netlist Studio: три программы в одной папке dist/netlist-studio/.
#
# Запуск из корня репозитория (нужна группа зависимостей build):
#
#     pyinstaller --noconfirm packaging/netlist-studio.spec
#
# Раскладка результата («onedir»):
#
#     dist/netlist-studio/
#         netlist-shell     оболочка, оконное приложение
#         netlist-editor    редактор, оконное приложение
#         netlist-checker   чекер, консольное приложение
#         _internal/        общие зависимости: Python, PySide6, Qt
#
# В Windows к именам программ добавляется .exe. Оболочка открывает
# встроенный редактор и ищет чекер рядом со своим исполняемым файлом.
# Каждая программа содержит свои модули Python; библиотеки Qt и
# интерпретатор в _internal общие и хранятся в одном экземпляре.

from pathlib import Path

PACKAGING = Path(SPECPATH)          # папка packaging/ с запускателями
ROOT = PACKAGING.parent             # корень репозитория: отсюда импортируется src

# Редактор подключает проверки чекера через importlib.import_module
# (EditorMainWindow.check_document). Такие импорты PyInstaller не видит,
# поэтому модули чекера перечислены явно, по файлам src/checker.
CHECKER_MODULES = sorted(
    f"src.checker.{path.stem}"
    for path in (ROOT / "src" / "checker").glob("*.py")
    if path.stem != "__main__"
)

# Параметры интерпретатора внутри собранного чекера. Собранная программа
# не читает переменные PYTHON* (PYTHONIOENCODING, PYTHONUNBUFFERED),
# которые при запуске из исходников задают оболочка (ProcessRunner)
# и эталонные тесты. Без них отчёт уходит в кодировке системы (в Windows
# это cp1251) и буферизуется. Поэтому кодировка UTF-8 и вывод без
# буфера включаются при сборке.
CHECKER_OPTIONS = [
    ("X utf8", None, "OPTION"),
    ("u", None, "OPTION"),
]

# (запускатель, имя программы, консольная ли, скрытые импорты, параметры)
PROGRAMS = [
    ("netlist_shell.py", "netlist-shell", False, CHECKER_MODULES, []),
    ("netlist_editor.py", "netlist-editor", False, CHECKER_MODULES, []),
    ("netlist_checker.py", "netlist-checker", True, [], CHECKER_OPTIONS),
]

collected = []
for script, name, console, hiddenimports, options in PROGRAMS:
    analysis = Analysis(
        [str(PACKAGING / script)],
        pathex=[str(ROOT)],
        hiddenimports=hiddenimports,
        datas=[] if console else [(str(ROOT / "assets"), "assets")],
        excludes=["tkinter"],
        noarchive=False,
    )
    pyz = PYZ(analysis.pure)
    exe = EXE(
        pyz,
        analysis.scripts,
        options,
        exclude_binaries=True,      # библиотеки кладёт COLLECT в _internal
        name=name,
        console=console,
        debug=False,
        strip=False,
        upx=False,
    )
    collected += [exe, analysis.binaries, analysis.datas]

COLLECT(
    *collected,
    name="netlist-studio",
    strip=False,
    upx=False,
)
