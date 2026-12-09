"""Драйвер эталонных тестов оболочки (tests/golden/shell).

Автор: К. Транович. Контракт: docs/interfaces.md, раздел 5 и п. 6.1.
Оболочка — программа с окном, поэтому командные файлы тестов вызывают
не её, а этот драйвер. Он поднимает настоящие MainWindow, CheckerDialog,
Settings и ProcessRunner без экрана (QT_QPA_PLATFORM=offscreen), делает
то, что сделал бы пользователь, и печатает то, что тот увидел бы.

Команды:
    args FILE         аргументы чекера из состояния диалога: FILE — json
                      с полями CheckerDialogState или ini, как Shell.conf;
    fill INI STATE    первый запуск: «Чекер…», заполнить форму из json,
                      «Закрыть», «Выход»; настройки пишутся в INI;
    show INI          следующий запуск: «Чекер…» и печать формы;
    run STATE         «Чекер…», форма из json, ProcessRunner.run_checker
                      (build_args формы); печать вывода чекера, кода
                      выхода и строки итога диалога.

Настройки — только во временном ini, не в настройках пользователя.
Модальные окна не открываются: драйвер печатает их текст. Пути этой
машины заменяются метками, чтобы эталон не зависел от компьютера.
Если задана переменная CHECKER (run_golden.py --checker), команда run
запускает этот собранный чекер (ключ paths/checker).

Запуск из папки теста (корень репозитория в PYTHONPATH):
    python -m tests.golden.shell.driver args state.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from dataclasses import fields
from pathlib import Path

from PySide6.QtCore import QEventLoop, QSettings, QTimer, qInstallMessageHandler
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QToolButton,
)

from src.shell.checker_dialog import CheckerDialog, build_args
from src.shell.main_window import MainWindow
from src.shell.process_runner import ProcessRunner
from src.shell.settings import CheckerDialogState, Settings

ROOT = Path(__file__).resolve().parents[3]
WAIT_MS = 60_000  # на один запуск чекера


def main(argv: list[str] | None = None) -> int:
    """Выполнить одну команду; 0 — драйвер отработал, 1 — нет."""
    args = _parser().parse_args(argv)
    if args.command == "args":
        return _print_args(Path(args.file))
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    # Платформа offscreen пишет в stderr служебные строки, в эталоне им
    # не место. Остальные сообщения Qt печатаются как есть.
    qInstallMessageHandler(_qt_message)
    _app = QApplication(["netlist-shell"])
    _print_modal_boxes()
    if args.command == "fill":
        return _fill(Path(args.ini), _read_state(Path(args.state)))
    if args.command == "show":
        return _show(Path(args.ini))
    with tempfile.TemporaryDirectory() as tmp:
        return _run(Path(tmp) / "shell.ini", _read_state(Path(args.state)))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m tests.golden.shell.driver",
        description="Оболочка без экрана для эталонных тестов.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("args").add_argument("file")
    fill = commands.add_parser("fill")
    fill.add_argument("ini")
    fill.add_argument("state")
    commands.add_parser("show").add_argument("ini")
    commands.add_parser("run").add_argument("state")
    return parser


def _print_args(source: Path) -> int:
    """Напечатать build_args по одному аргументу в строке, в кавычках JSON.

    Кавычки показывают границы: «report file.txt» с пробелом — один
    аргумент. Ошибку формы печатаем так, как её показал бы диалог.
    """
    if source.suffix == ".ini":
        state = _settings(source).checker_dialog_state()
    else:
        state = _read_state(source)
    try:
        args = build_args(state)
    except ValueError as error:
        print(f"окно «Проверка не запущена»: {error}")
        return 1
    for arg in args:
        print(json.dumps(arg, ensure_ascii=False))
    return 0


def _fill(ini: Path, state: CheckerDialogState) -> int:
    """Первый запуск: заполнить форму, «Закрыть» в диалоге, «Выход»."""
    window, _runner, dialog = _open_dialog(ini)
    dialog.set_state(state)
    dialog.findChild(QPushButton, "close_button").click()
    window.findChild(QToolButton, "exit_button").click()
    print("форма заполнена, диалог закрыт, оболочка закрыта")
    return 0


def _show(ini: Path) -> int:
    """Следующий запуск: что пользователь видит в открытой форме."""
    _window, _runner, dialog = _open_dialog(ini)
    state = dialog.state()
    for item in fields(state):
        value = json.dumps(getattr(state, item.name), ensure_ascii=False)
        print(f"{item.name} = {_portable(value)}")
    return 0


def _run(ini: Path, state: CheckerDialogState) -> int:
    """Запустить чекер через ProcessRunner и дождаться итога в диалоге.

    Кнопку «Запустить» не нажимаем: она сама отказывается от
    несуществующего файла, а нужен и такой запуск (код 3).
    """
    settings = _settings(ini)
    if os.environ.get("CHECKER"):
        settings.set("paths/checker", [os.environ["CHECKER"]])
    _window, runner, dialog = _open_dialog(ini, settings)
    dialog.set_state(state)
    try:
        args = build_args(dialog.state())
    except ValueError as error:
        print(f"окно «Проверка не запущена»: {error}")
        return 1
    codes: list[int] = []
    loop = QEventLoop()
    runner.checkerFinished.connect(codes.append)
    runner.checkerFinished.connect(loop.quit)
    runner.failedToStart.connect(loop.quit)
    QTimer.singleShot(WAIT_MS, loop.quit)
    runner.run_checker(args)
    if runner.is_checker_running():
        loop.exec()
    output = dialog.findChild(QPlainTextEdit, "checker_output")
    for line in output.toPlainText().splitlines():
        print(_portable(line))
    if not codes:
        runner.kill_checker()
        print(f"чекер не завершился за {WAIT_MS // 1000} с")
        return 1
    print(f"checkerFinished: {codes[0]}")
    result = dialog.findChild(QLabel, "checker_result").text()
    print(f"строка итога: {_portable(result)}")
    return 0


def _open_dialog(ini: Path, settings: Settings | None = None
                 ) -> tuple[MainWindow, ProcessRunner, CheckerDialog]:
    """Открыть оболочку на ini и нажать «Чекер…», как пользователь.

    Окно и ProcessRunner возвращаются, чтобы вызывающий держал ссылки:
    иначе сборщик мусора удалил бы их вместе с процессом чекера.
    """
    settings = settings or _settings(ini)
    runner = ProcessRunner(settings)
    window = MainWindow(settings, runner)
    window.show()
    window.findChild(QToolButton, "checker_button").click()
    return window, runner, window.findChild(CheckerDialog)


def _settings(ini: Path) -> Settings:
    return Settings(QSettings(str(ini), QSettings.Format.IniFormat))


def _read_state(path: Path) -> CheckerDialogState:
    """Поля, которых нет в json, остаются как в новой форме."""
    return CheckerDialogState(**json.loads(path.read_text(encoding="utf-8")))


def _print_modal_boxes() -> None:
    """Печатать окна сообщений вместо модального ожидания нажатия."""
    def box(_parent, title, text, *_rest):
        print(f"окно «{title}»: {_portable(text)}")
        return QMessageBox.StandardButton.Ok

    QMessageBox.warning = box
    QMessageBox.critical = box


def _qt_message(_kind, _context, message: str) -> None:
    # «This plugin does not support raise()» и т. п.: окна без экрана.
    if not message.startswith(("This plugin does not support",
                               "QFontDatabase: Cannot find font directory")):
        print(message, file=sys.stderr)


def _portable(text: str) -> str:
    """Заменить пути этой машины метками; разделитель — всегда «/».

    Папка теста — «.», временная папка — $GOLDEN_TMP, корень — <корень>.
    Длинные пути заменяются раньше: папка теста лежит внутри корня.
    """
    marks = [(Path.cwd(), "."), (ROOT, "<корень>")]
    if os.environ.get("GOLDEN_TMP"):
        marks.append((Path(os.environ["GOLDEN_TMP"]), "$GOLDEN_TMP"))
    marks.sort(key=lambda item: len(str(item[0])), reverse=True)
    for path, mark in marks:
        for form in {str(path), path.as_posix()}:
            text = re.sub(re.escape(form) + r"([\\/][^\s'\"]*)?",
                          lambda found, mark=mark: mark + (
                              found.group(1) or "").replace("\\", "/"),
                          text)
    return text


if __name__ == "__main__":
    raise SystemExit(main())
