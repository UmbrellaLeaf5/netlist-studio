"""Драйвер эталонных тестов редактора (tests/golden/editor, автор А. Пронин).

Контракт: docs/interfaces.md, п. 3.7, 6.2 и раздел 8. Редактор — программа
с окном, поэтому командные файлы тестов вызывают не его, а этот драйвер.
Драйвер без участия человека поднимает настоящий ``EditorMainWindow`` без
экрана (``QT_QPA_PLATFORM=offscreen``), по очереди выполняет действия
пользователя и печатает то, что тот увидел бы: открыт ли документ,
сообщения панели диагностики, окна с сообщениями, сохранённый ``.net``
и файлы рядом с ним.

Входной файл и его спутники (``.sch.json``, ``.history.json``) копируются
во временную папку внутри ``$GOLDEN_TMP``: папка теста не меняется.
Настройки окна пишутся во временный ini-файл, а не в настройки
пользователя. Модальные окна не открываются: драйвер печатает их текст
и отвечает сам — кнопкой по умолчанию или ответом из ``answer``. Пути,
номера процессов, имя компьютера и время заменяются метками, чтобы
эталон не зависел от машины.

Запуск из корня репозитория:
    python -m tests.golden.editor.driver input.net open save net
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QSettings, QtMsgType, qInstallMessageHandler
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QInputDialog,
    QMessageBox,
)

from src.editor.canvas import AddBlockCommand, AddInstanceCommand
from src.editor.file_manager import history_path, lock_path, schematic_path
from src.editor.main_window import EditorMainWindow

ROOT = Path(__file__).resolve().parents[3]

# Имя действия -> число его аргументов.
ACTIONS = {
    "open": 0,
    "save": 0,
    "close": 0,
    "undo": 0,
    "redo": 0,
    "add-block": 1,
    "add-inst": 4,
    "autosave": 0,
    "answer": 1,
    "other-open": 0,
    "other-crash": 0,
    "edit-outside": 0,
    "net": 0,
    "files": 0,
    "lock": 0,
    "history": 0,
    "layout": 0,
}

ACTIONS_HELP = """\
действия (выполняются по порядку):
  open                  Файл → Открыть входной файл
  save                  Файл → Сохранить
  close                 закрыть окно; следующее действие откроет новое
  undo, redo            Отменить (Ctrl+Z), Повторить (Ctrl+Y)
  add-block ИМЯ         команда «Добавить блок» в конец списка блоков
  add-inst БЛОК ИМЯ ВИД ТИП
                        команда «Добавить инстанс» (ВИД: sub или prim)
  autosave              автосохранение, как по таймеру
  answer КНОПКА         ответ на следующий вопрос:
                        yes, no, save, discard, cancel
  other-open            другой редактор открыл файл и держит его
  other-crash           другой редактор открыл файл и аварийно завершился
  edit-outside          дописать в .net комментарий другой программой
  net                   напечатать сохранённый .net
  files                 напечатать файлы документа
  lock                  напечатать содержимое .net.lock
  history               напечатать состояние истории правок
  layout                напечатать положение объектов схемы

код выхода: 0 — все действия удались; 1 — какое-то не удалось (документ
не открыт, не сохранён, отменять нечего); 2 — неверные аргументы.
"""

BUTTONS = {
    "yes": (QMessageBox.Yes, "Да"),
    "no": (QMessageBox.No, "Нет"),
    "save": (QMessageBox.Save, "Сохранить"),
    "discard": (QMessageBox.Discard, "Не сохранять"),
    "cancel": (QMessageBox.Cancel, "Отмена"),
}

# Другой экземпляр редактора: держит документ через FileManager, пока
# открыт его stdin. Окно ему не нужно, блокировку ставит FileManager.
OTHER_EDITOR = """\
import os, sys
from src.core.parser import NetlistParser
from src.core.serializer import NetlistSerializer
from src.editor.file_manager import FileManager
manager = FileManager(NetlistParser(), NetlistSerializer())
manager.open(sys.argv[1])
print(f"ready {os.getpid()}", flush=True)
sys.stdin.read()
manager.close()
"""

# Предупреждение платформы offscreen при показе окна, к редактору
# отношения не имеет.
QT_NOISE = (
    "does not support propagateSizeHints",
    "QFontDatabase: Cannot find font directory",
)


def _say(text: str = "") -> None:
    print(text, flush=True)


def _number(value: object) -> str:
    try:
        return f"{float(value):g}"
    except (TypeError, ValueError):
        return repr(value)


class Driver:
    """Окно редактора и действия пользователя над одним документом."""

    def __init__(self, source: Path, work: Path) -> None:
        # Не записывать геометрию и историю в профиль пользователя.
        state = work / "state"
        os.environ["LOCALAPPDATA" if os.name == "nt" else "XDG_STATE_HOME"] = str(state)
        self.app = QApplication.instance() or QApplication(
            ["netlist-editor"]
        )
        self.work = work
        self.doc = work / "doc"
        self.doc.mkdir()
        self.path = self.doc / source.name
        for companion in self._companions(source):
            if companion.exists():
                shutil.copyfile(companion, self.doc / companion.name)
        self.settings_file = work / "editor.ini"
        self.window: EditorMainWindow | None = None
        self.answer: str | None = None
        self.accepted: bool | None = None
        self.panel: list[str] = []
        self.others: list[subprocess.Popen] = []
        self.owners = {os.getpid(): "<этот редактор>"}
        self.prefixes = sorted(
            {str(self.doc) + os.sep, os.path.realpath(self.doc) + os.sep},
            key=len, reverse=True,
        )

    @staticmethod
    def _companions(source: Path) -> list[Path]:
        stem = source.name.removesuffix(".net")
        return [
            source,
            source.with_name(stem + ".sch.json"),
            source.with_name(stem + ".history.json"),
        ]

    # ---- вывод ---------------------------------------------------------
    def clean(self, text: str) -> str:
        """Убрать из текста пути, pid, имя компьютера и время."""

        flags = re.IGNORECASE if os.name == "nt" else 0
        for path in self._state_files():
            text = re.sub(re.escape(str(path)), lambda _: f"state/{path.name}",
                          text, flags=flags)
        for prefix in self.prefixes:
            text = re.sub(re.escape(prefix), "", text, flags=flags)
        text = re.sub(
            r"pid=(\d+)",
            lambda m: "pid=" + self.owners.get(int(m.group(1)), m.group(1)),
            text,
        )
        text = re.sub(
            r"host=([^\s,]+)",
            lambda m: "host=" + (
                "<этот компьютер>" if m.group(1) == socket.gethostname()
                else m.group(1)
            ),
            text,
        )
        return re.sub(r"time=(\S+)", self._time, text)

    @staticmethod
    def _time(match: re.Match) -> str:
        # Метка ставится только на время в формате ISO-8601, иначе
        # ошибка формата блокировки (п. 1.8) видна в выводе.
        try:
            datetime.fromisoformat(match.group(1))
        except ValueError:
            return match.group(0)
        return "time=<время>"

    def say(self, text: str = "") -> None:
        _say(self.clean(text))

    def _print_panel(self, force: bool = False) -> None:
        lines = []
        if self.window is not None:
            panel = self.window.diagnostics_list
            lines = [panel.item(row).text() for row in range(panel.count())]
        if lines != self.panel or (force and lines):
            _say("панель «Диагностика»:")
            for line in lines:
                self.say("  " + line)
        self.panel = lines

    # ---- окна-сообщения ------------------------------------------------
    def install_dialogs(self) -> None:
        """Заменить модальные окна печатью их текста и ответом драйвера."""

        def message(_parent, title, text, *_args, **_kwargs):
            self.say(f"окно «{title}»: {text}")
            return QMessageBox.Ok

        def question(_parent, title, text, buttons=QMessageBox.Yes
                     | QMessageBox.No, default=QMessageBox.NoButton):
            name, self.answer = self.answer, None
            if name is not None and BUTTONS[name][0] & buttons:
                button = BUTTONS[name][0]
            else:
                button = default
            label = next(
                (label for value, label in BUTTONS.values()
                 if value == button),
                str(button),
            )
            self.say(f"вопрос «{title}»: {text} — {label}")
            return button

        def cancelled(_parent=None, title="", *_args, **_kwargs):
            self.say(f"окно «{title}»: отменено")
            return ("", "")

        def text_input(_parent=None, title="", *_args, **_kwargs):
            self.say(f"окно «{title}»: отменено")
            return ("", False)

        def number_input(_parent=None, title="", *_args, **_kwargs):
            self.say(f"окно «{title}»: отменено")
            return (0, False)

        def dialog(widget):
            self.say(f"окно «{widget.windowTitle()}»: отменено")
            return QDialog.Rejected

        for name in ("critical", "warning", "information", "about"):
            setattr(QMessageBox, name, message)
        QMessageBox.question = question
        QFileDialog.getOpenFileName = cancelled
        QFileDialog.getSaveFileName = cancelled
        QInputDialog.getText = text_input
        QInputDialog.getInt = number_input
        QDialog.exec = dialog

    @staticmethod
    def install_qt_messages() -> None:
        def handler(kind, _context, text):
            if any(noise in text for noise in QT_NOISE):
                return
            if kind != QtMsgType.QtDebugMsg:
                print(f"Qt: {text}", file=sys.stderr, flush=True)

        qInstallMessageHandler(handler)

    # ---- окно ------------------------------------------------------------
    def _window(self) -> EditorMainWindow:
        if self.window is None:
            settings = QSettings(
                str(self.settings_file), QSettings.IniFormat
            )
            self.window = EditorMainWindow(settings)
            self.window.canvas.committed.connect(self._on_committed)
            self.window.show()
            self.app.processEvents()
        return self.window

    def _on_committed(self, ok: bool) -> None:
        self.accepted = ok

    def _report_commit(self) -> None:
        if self.accepted is True:
            _say("изменения приняты")
        elif self.accepted is False:
            _say("изменения не приняты: есть ошибки")

    # ---- действия --------------------------------------------------------
    def run(self, actions: list[tuple[str, list[str]]]) -> int:
        failed = False
        try:
            for name, args in actions:
                _say("== " + " ".join([name, *args]))
                handler = getattr(self, "do_" + name.replace("-", "_"))
                self.accepted = None
                if handler(*args) is False:
                    failed = True
                self.app.processEvents()
                self._print_panel(force=name == "open")
        finally:
            self.stop_others()
        return 1 if failed else 0

    def do_open(self) -> bool:
        ok = self._window().open_document(str(self.path))
        _say("документ открыт" if ok else "документ не открыт")
        return ok

    def do_save(self) -> bool:
        ok = self._window().save_document()
        _say("сохранено" if ok else "не сохранено")
        return ok

    def do_close(self) -> bool:
        window = self._window()
        if not window.close():
            _say("закрытие отменено")
            return False
        _say("окно закрыто")
        self.window = None
        self.panel = []
        return True

    def do_undo(self) -> bool:
        window = self._window()
        text = window.undo_stack.undo_text()
        if not window.palette.undo_action.isEnabled():
            _say("отменять нечего")
            return False
        window.palette.undo_action.trigger()
        _say(f"отменено: {text}")
        self._report_commit()
        return True

    def do_redo(self) -> bool:
        window = self._window()
        text = window.undo_stack.redo_text()
        if not window.palette.redo_action.isEnabled():
            _say("повторять нечего")
            return False
        window.palette.redo_action.trigger()
        _say(f"повторено: {text}")
        self._report_commit()
        return True

    def do_add_block(self, name: str) -> bool:
        window = self._window()
        index = len(window.canvas.draft.blocks())
        window.undo_stack.push(AddBlockCommand(name, index))
        self._report_commit()
        return self.accepted is not False

    def do_add_inst(
        self, block: str, name: str, kind: str, type_name: str
    ) -> bool:
        window = self._window()
        window.undo_stack.push(
            AddInstanceCommand(block, name, kind, type_name, (300.0, 300.0))
        )
        self._report_commit()
        return self.accepted is not False

    def do_autosave(self) -> bool:
        autosave = self._window().autosave
        if not autosave.enabled:
            _say("автосохранение выключено")
            return False
        results: list[str] = []
        autosave.saved.connect(
            lambda path: results.append(f"записан {path}")
        )
        autosave.failed.connect(
            lambda text: results.append(f"не удалось: {text}")
        )
        # Таймер вызывает тот же flush(); ждать его не нужно.
        ok = autosave.flush()
        for line in results or ["изменений нет"]:
            self.say(f"автосохранение: {line}")
        return ok

    def do_answer(self, name: str) -> bool:
        self.answer = name
        return True

    def _start_other(self) -> subprocess.Popen:
        other = subprocess.Popen(
            [sys.executable, "-c", OTHER_EDITOR, str(self.path)],
            cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True,
        )
        self.others.append(other)
        ready = other.stdout.readline().strip().split()
        if len(ready) != 2 or ready[0] != "ready" or not ready[1].isdigit():
            raise RuntimeError("другой редактор не открыл документ")
        # Windows-лаунчер виртуального окружения может иметь свой PID.
        self.owners[int(ready[1])] = "<другой редактор>"
        return other

    def do_other_open(self) -> bool:
        self._start_other()
        _say(f"другой редактор открыл {self.path.name}")
        return True

    def do_other_crash(self) -> bool:
        other = self._start_other()
        other.kill()
        other.wait()
        _say(
            f"другой редактор открыл {self.path.name} "
            f"и аварийно завершился"
        )
        return True

    def stop_others(self) -> None:
        for other in self.others:
            if other.poll() is None:
                other.stdin.close()
                try:
                    other.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    other.kill()
                    other.wait()
            other.stdout.close()

    def do_edit_outside(self) -> bool:
        with open(self.path, "a", encoding="ascii", newline="\n") as stream:
            stream.write("# changed outside the editor\n")
        _say(f"в {self.path.name} дописан комментарий")
        return True

    def do_net(self) -> bool:
        if not self.path.exists():
            _say(f"{self.path.name}: файла нет")
            return False
        text = self.path.read_bytes().decode("utf-8", errors="replace")
        sys.stdout.write(text)
        if text and not text.endswith("\n"):
            _say()
            _say("(нет перевода строки в конце файла)")
        sys.stdout.flush()
        return True

    def do_files(self) -> bool:
        for path in sorted(self.doc.iterdir()):
            # Пустой .lock.guard нужен flock в Linux и остаётся после
            # закрытия (п. 3.1); в Windows его нет, в эталон не входит.
            if not path.name.endswith(".lock.guard"):
                _say(path.name)
        for path in self._state_files():
            if path.is_file():
                _say(f"state/{path.name}")
        return True

    def _state_files(self) -> tuple[Path, Path]:
        return (Path(history_path(str(self.path))), Path(schematic_path(str(self.path))))

    def do_lock(self) -> bool:
        marker = Path(lock_path(str(self.path)))
        if not marker.exists():
            _say(f"{marker.name}: нет")
            return True
        text = marker.read_text(encoding="utf-8", errors="replace")
        self.say(f"{marker.name}: {text.strip()}")
        return True

    def do_history(self) -> bool:
        stack = self._window().undo_stack
        _say(f"история: шагов {stack.count}, выполнено {stack.index}")
        _say(f"отменить: {stack.undo_text() or '—'}")
        _say(f"повторить: {stack.redo_text() or '—'}")
        return True

    def do_layout(self) -> bool:
        schematic = self._window().canvas.schematic()
        for name, block in schematic["blocks"].items():
            frame = ", ".join(_number(value) for value in block["frame"])
            _say(f"{name}: рамка {frame}")
            for pin, data in block["pins"].items():
                _say(
                    f"  пин {pin}: {data.get('side')} "
                    f"{_number(data.get('offset'))}"
                )
            for inst, data in block["instances"].items():
                pos = ", ".join(_number(value) for value in data["pos"])
                _say(f"  инстанс {inst}: {pos}")
        return True


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m tests.golden.editor.driver",
        description="Действия пользователя в редакторе без экрана.",
        epilog=ACTIONS_HELP,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file", metavar="FILE", help="входной файл .net")
    parser.add_argument("actions", nargs="*", metavar="ДЕЙСТВИЕ")
    return parser


def parse_actions(
    parser: argparse.ArgumentParser, words: list[str]
) -> list[tuple[str, list[str]]]:
    actions = []
    index = 0
    while index < len(words):
        name = words[index]
        if name not in ACTIONS:
            parser.error(f"неизвестное действие: {name}")
        count = ACTIONS[name]
        args = words[index + 1:index + 1 + count]
        if len(args) < count:
            parser.error(f"действию {name} нужно аргументов: {count}")
        if name == "answer" and args[0] not in BUTTONS:
            parser.error(f"неизвестная кнопка: {args[0]}")
        actions.append((name, args))
        index += 1 + count
    return actions


def main(argv: list[str] | None = None) -> int:
    """Точка входа ``python -m tests.golden.editor.driver``."""

    parser = build_arg_parser()
    args = parser.parse_args(argv)
    actions = parse_actions(parser, args.actions)
    source = Path(args.file)
    if not source.is_file():
        parser.error(f"нет входного файла: {source}")
    # Окно не показывается на экране, даже если драйвер запущен вручную.
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    with tempfile.TemporaryDirectory(
        prefix="editor-", dir=os.environ.get("GOLDEN_TMP"),
        ignore_cleanup_errors=True,
    ) as work:
        driver = Driver(source, Path(work))
        driver.install_qt_messages()
        driver.install_dialogs()
        return driver.run(actions)


if __name__ == "__main__":
    raise SystemExit(main())
