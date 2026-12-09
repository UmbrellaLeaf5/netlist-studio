"""Юнит-тесты оболочки, docs/interfaces.md, раздел 5 и п. 6.1.

Автор тестов: К. Транович. Проверяемые модули: К. Транович
(src/shell: settings, checker_dialog, process_runner, main_window).

Запуск из корня репозитория:
    python3 -m tests.shell.test_shell      (краткий отчёт)
    python3 -m unittest tests.shell.test_shell -v

Настройки пишутся только во временный ini (QSettings в формате INI):
настройки пользователя (~/.config/Netlist) тесты не трогают. Окна
создаются без экрана (QT_QPA_PLATFORM=offscreen). ProcessRunner
запускает настоящий чекер (python -m src.checker) на временных
нетлистах. Редактор заменён короткой программой на Python: она
записывает в файл, с какими аргументами её запустили и нашёлся ли
пакет src.
"""

from __future__ import annotations

import dataclasses
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from PySide6.QtCore import QSettings, QSize
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QToolButton,
    QWidget,
)

from src.checker.cli import build_arg_parser
from src.editor.main_window import EditorMainWindow
from src.shell.checker_dialog import CheckerDialog, build_args
from src.shell.main_window import MainWindow
from src.shell.process_runner import ProcessRunner
from src.shell.settings import CheckerDialogState, Settings

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
APP = QApplication.instance() or QApplication([])
WAIT_MS = 60_000  # чекер и «редактор» — отдельные процессы Python

# Ошибок нет: все пины подключены, обе цепи используются.
CLEAN = """\
primitive R a b

block main
  pin x n1
  pin y n2
  net n1
  net n2
  inst r1 prim R
  r1.a n1
  r1.b n2
end
"""

# Ровно одна ошибка: цепь n2 (строка 6) ни к чему не подключена, E603.
BROKEN = """\
primitive R a b

block main
  pin x n1
  net n1
  net n2
  inst r1 prim R
  r1.a n1
  r1.b n1
end
"""

# Заменяет редактор: пишет в файл argv[1] аргументы после него и то,
# нашёлся ли src.editor (без этого «-m src.editor» не запустится).
FAKE_EDITOR = """\
import importlib.util, json, os, sys
found = importlib.util.find_spec("src.editor") is not None
with open(sys.argv[1] + ".tmp", "w") as file:
    json.dump({"args": sys.argv[2:], "src_found": found}, file)
os.replace(sys.argv[1] + ".tmp", sys.argv[1])
"""


def settings(folder):
    """Settings на временном ini; тот же folder — «следующий запуск»."""
    path = str(Path(folder) / "shell.ini")
    return Settings(QSettings(path, QSettings.Format.IniFormat))


def state(**values):
    return CheckerDialogState(**values)


def write(folder, name, text):
    path = Path(folder) / name
    path.write_text(text, encoding="utf-8")
    return path


def run_checker(runner, args):
    """Запустить чекер и дождаться итога: (код, строки вывода)."""
    lines = []
    runner.checkerOutput.connect(lines.append)
    finished = QSignalSpy(runner.checkerFinished)
    if not runner.run_checker(args):
        raise AssertionError("run_checker отказал: чекер уже работает")
    if not finished.wait(WAIT_MS):
        runner.kill_checker()
        raise AssertionError(f"чекер не завершился за {WAIT_MS} мс")
    return finished.at(0)[0], lines


def wait_for_json(path):
    """Отдельный процесс ничего не сообщает оболочке, поэтому ждём файл."""
    deadline = time.monotonic() + WAIT_MS / 1000
    while not path.exists():
        if time.monotonic() > deadline:
            raise AssertionError(f"процесс не записал {path.name}")
        time.sleep(0.05)
    return json.loads(path.read_text(encoding="utf-8"))


def from_foreign_folder(test, folder):
    """Как «cd /tmp && python /путь/main.py»: чужая папка, нет PYTHONPATH."""
    test.addCleanup(os.chdir, os.getcwd())
    os.chdir(folder)
    environment = mock.patch.dict(os.environ)
    environment.start()
    test.addCleanup(environment.stop)
    os.environ.pop("PYTHONPATH", None)


class TempFolderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        # Модальное окно без экрана ждало бы нажатия вечно.
        for name in ("warning", "critical"):
            patcher = mock.patch.object(QMessageBox, name)
            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)


class SettingsTests(TempFolderTest):
    def test_01_defaults_of_5_1(self):
        s = settings(self.folder)
        self.assertEqual(s.checker_dialog_state(), state(
            input_file="",
            checks=["syntax", "hierarchy", "cycle", "subckt", "pin", "net"],
            primitives_file="", top="main", flat_nets=False,
            warnings_as_errors=False, no_warnings=False,
            output_format="text", max_errors=0, extra_args=""))
        self.assertEqual(s.get("window/geometry", "нет"), "нет")
        # Чтение не записывает значения по умолчанию: файла всё ещё нет.
        self.assertFalse((self.folder / "shell.ini").exists())

    def test_02_saved_state_is_read_by_next_run(self):
        saved = state(input_file="схемы/my design.net",
                      checks=["hierarchy", "pin"],
                      primitives_file="C:/lib, v2/prims.net", top="top_1",
                      flat_nets=True, warnings_as_errors=True,
                      no_warnings=True, output_format="json", max_errors=7,
                      extra_args='--output "отчёт 1.txt" -q')
        settings(self.folder).save_checker_dialog_state(saved)
        # Новый QSettings на том же файле — как следующий запуск оболочки.
        self.assertEqual(settings(self.folder).checker_dialog_state(), saved)

    def test_03_one_check_and_no_checks(self):
        # INI хранит список из одного элемента строкой, пустой — @Invalid().
        for checks in (["pin"], []):
            with self.subTest(checks=checks):
                settings(self.folder).save_checker_dialog_state(
                    state(checks=checks))
                self.assertEqual(
                    settings(self.folder).checker_dialog_state().checks,
                    checks)

    def test_04_damaged_values_fall_back_to_defaults(self):
        write(self.folder, "shell.ini",
              "[checker]\n"
              "input_file=a.net\n"
              "checks=pin, bogus\n"
              "flat_nets=maybe\n"
              "warnings_as_errors=true\n"
              "output_format=xml\n"
              "max_errors=-3\n")
        # Испорченное поле не мешает открыть диалог: остальные сохраняются.
        self.assertEqual(settings(self.folder).checker_dialog_state(),
                         state(input_file="a.net", warnings_as_errors=True))

    def test_05_invalid_state_is_not_saved(self):
        s = settings(self.folder)
        for bad, error in ((state(max_errors=-1), ValueError),
                           (state(output_format="xml"), ValueError),
                           (state(checks="pin"), TypeError)):
            with self.subTest(bad=bad), self.assertRaises(error):
                s.save_checker_dialog_state(bad)
        self.assertFalse((self.folder / "shell.ini").exists())

    def test_06_default_commands_from_sources(self):
        s = settings(self.folder)
        self.assertIsNone(s.editor_command())
        self.assertEqual(s.checker_command(),
                         [sys.executable, "-m", "src.checker"])

    def test_07_frozen_build_uses_neighbour_checker(self):
        exe = ".exe" if os.name == "nt" else ""
        dist = self.folder / "dist" / "netlist-studio"
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(sys, "executable",
                                  str(dist / f"netlist-shell{exe}")):
            s = settings(self.folder)
            self.assertIsNone(s.editor_command())
            self.assertEqual(s.checker_command(),
                             [str(dist / f"netlist-checker{exe}")])

    def test_08_paths_keys_win_in_both_modes(self):
        s = settings(self.folder)
        s.set("paths/editor", ["/opt/my editor/run", "--new-window"])
        s.set("paths/checker", "C:/Program Files/netlist-checker.exe")
        s.sync()
        for frozen in (False, True):
            with self.subTest(frozen=frozen), \
                    mock.patch.object(sys, "frozen", frozen, create=True):
                again = settings(self.folder)
                self.assertEqual(again.editor_command(),
                                 ["/opt/my editor/run", "--new-window"])
                # Строка — один путь, а не командная строка для разбора.
                self.assertEqual(again.checker_command(),
                                 ["C:/Program Files/netlist-checker.exe"])

    def test_09_bad_paths_value(self):
        s = settings(self.folder)
        for value in ([], [""], ["ok", 5], ["ok\0"]):
            with self.subTest(value=value):
                s.set("paths/checker", value)
                with self.assertRaises(ValueError):
                    s.checker_command()

    def test_10_get_set_and_key_check(self):
        s = settings(self.folder)
        s.set("window/geometry", b"\x01\x02")
        self.assertEqual(bytes(s.get("window/geometry")), b"\x01\x02")
        with self.assertRaises(ValueError):
            s.get(" ")
        with self.assertRaises(TypeError):
            s.set(None, 1)


class BuildArgsTests(unittest.TestCase):
    def test_01_example_of_5_3(self):
        args = build_args(state(input_file="design.net",
                                checks=["hierarchy", "pin"],
                                primitives_file="lib.net",
                                warnings_as_errors=True))
        self.assertEqual(args, ["design.net", "--checks", "hierarchy,pin",
                                "--primitives", "lib.net", "--format",
                                "text", "-W"])

    def test_02_default_form(self):
        self.assertEqual(
            build_args(state(input_file="design.net")),
            ["design.net", "--checks", "syntax,hierarchy,cycle,subckt,pin,net",
             "--format", "text"])

    def test_03_all_options(self):
        args = build_args(state(
            input_file="design.net", checks=["pin", "net"],
            primitives_file="lib.net", top="top_1", flat_nets=True,
            warnings_as_errors=True, no_warnings=True, output_format="json",
            max_errors=5, extra_args="--lenient-primitives"))
        self.assertEqual(args, [
            "design.net", "--checks", "pin,net", "--primitives", "lib.net",
            "--top", "top_1", "--format", "json", "--flat-nets", "-W",
            "--no-warnings", "--max-errors", "5", "--lenient-primitives"])

    def test_04_checker_cli_understands_every_option(self):
        # Согласование с М. Шифриным (п. 6.3): настоящий парсер CheckerCLI
        # понимает каждый параметр формы так, как он задуман в диалоге.
        args = build_args(state(
            input_file="design.net", checks=["pin", "net"],
            primitives_file="lib.net", top="top_1", flat_nets=True,
            warnings_as_errors=True, no_warnings=True, output_format="json",
            max_errors=5, extra_args="--lenient-primitives"))
        parsed = build_arg_parser().parse_args(args)
        self.assertEqual(
            (parsed.file, parsed.checks, parsed.primitives, parsed.top,
             parsed.flat_nets, parsed.warnings_as_errors, parsed.no_warnings,
             parsed.format, parsed.max_errors, parsed.lenient_primitives),
            ("design.net", ["pin", "net"], "lib.net", "top_1",
             True, True, True, "json", 5, True))

    def test_05_top_only_when_not_main(self):
        # main — значение CheckerCLI по умолчанию; в примере п. 5.3 его нет.
        self.assertNotIn("--top", build_args(state(input_file="a.net")))
        self.assertEqual(build_args(state(input_file="a.net", checks=["pin"],
                                          top="core")),
                         ["a.net", "--checks", "pin", "--top", "core",
                          "--format", "text"])

    def test_06_zero_max_errors_is_not_passed(self):
        self.assertNotIn("--max-errors",
                         build_args(state(input_file="a.net", max_errors=0)))

    def test_07_extra_args_keep_quoted_spaces_and_go_last(self):
        args = build_args(state(input_file="a.net", no_warnings=True,
                                extra_args='--output "отчёт 1.txt" -q'))
        self.assertEqual(args[-5:], ["text", "--no-warnings", "--output",
                                     "отчёт 1.txt", "-q"])

    def test_08_form_not_ready_for_launch(self):
        cases = {
            "нет файла": state(input_file="  "),
            "файл похож на опцию": state(input_file="-a.net"),
            "библиотека похожа на опцию": state(input_file="a.net",
                                                primitives_file="-lib.net"),
            "нет проверок": state(input_file="a.net", checks=[]),
            "плохой корень": state(input_file="a.net", top="1top"),
            "корень — ключевое слово": state(input_file="a.net", top="block"),
            "незакрытая кавычка": state(input_file="a.net",
                                        extra_args='--output "a'),
        }
        for name, form in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                build_args(form)

    def test_09_quote_error_is_in_russian(self):
        # Сообщение показывает окно «Проверка не запущена» (ревью: был
        # английский текст shlex «No closing quotation»).
        with self.assertRaises(ValueError) as caught:
            build_args(state(input_file="a.net", extra_args="'a"))
        self.assertIn("не закрыта кавычка", str(caught.exception))

    def test_10_form_is_not_modified(self):
        form = state(input_file="a.net", checks=["pin", "hierarchy"],
                     extra_args="-q")
        before = dataclasses.replace(form, checks=list(form.checks))
        build_args(form)
        self.assertEqual(form, before)

    def test_11_wrong_types(self):
        for form in (state(input_file="a.net", max_errors="5"),
                     state(input_file=Path("a.net")),
                     state(input_file="a.net", checks="pin")):
            with self.subTest(form=form), self.assertRaises(TypeError):
                build_args(form)


class CheckerDialogTests(TempFolderTest):
    def setUp(self):
        super().setUp()
        self.settings = settings(self.folder)
        self.dialog = CheckerDialog(self.settings)

    def widget(self, kind, name):
        return self.dialog.findChild(kind, name)

    def test_01_form_opens_with_saved_state(self):
        saved = state(input_file="a.net", checks=["cycle"], top="top_1",
                      flat_nets=True, output_format="json", max_errors=3,
                      extra_args="-q")
        self.settings.save_checker_dialog_state(saved)
        self.assertEqual(CheckerDialog(settings(self.folder)).state(), saved)

    def test_02_close_button_saves_form(self):
        form = state(input_file="a.net", checks=["pin", "net"],
                     no_warnings=True, extra_args='-o "r 1.txt"')
        self.dialog.show()
        self.dialog.set_state(form)
        self.widget(QPushButton, "close_button").click()
        self.assertFalse(self.dialog.isVisible())
        self.assertEqual(settings(self.folder).checker_dialog_state(), form)

    def test_03_run_button_saves_and_requests_args(self):
        netlist = write(self.folder, "a.net", CLEAN)
        form = state(input_file=str(netlist), checks=["pin"])
        requested = []
        self.dialog.runRequested.connect(requested.append)
        self.dialog.set_state(form)
        self.widget(QPushButton, "run_button").click()
        self.assertEqual(requested, [build_args(form)])
        self.assertEqual(settings(self.folder).checker_dialog_state(), form)

    def test_04_missing_file_is_not_launched(self):
        requested = []
        self.dialog.runRequested.connect(requested.append)
        self.dialog.set_state(state(input_file=str(self.folder / "нет.net")))
        self.widget(QPushButton, "run_button").click()
        self.assertEqual(requested, [])
        self.assertEqual(self.warning.call_args.args[1],
                         "Проверка не запущена")

    def test_05_exit_codes_0_1_2_3_differ(self):
        texts = {}
        for code in (0, 1, 2, 3):
            self.dialog.show_exit_code(code)
            texts[code] = self.widget(QLabel, "checker_result").text()
        self.assertTrue(texts[0].startswith("Ошибок нет"))
        self.assertTrue(texts[1].startswith("Найдены ошибки"))
        self.assertTrue(texts[2].startswith("Ошибка запуска"))
        self.assertTrue(texts[3].startswith("Ошибка запуска"))
        for code, text in texts.items():
            self.assertTrue(text.endswith(f". Код завершения: {code}."), text)
        # Различаются сами сообщения, а не только номер кода в конце.
        messages = {text.split(". Код")[0] for text in texts.values()}
        self.assertEqual(len(messages), 4)


class ProcessRunnerTests(TempFolderTest):
    def setUp(self):
        super().setUp()
        self.settings = settings(self.folder)
        self.runner = ProcessRunner(self.settings)
        self.clean = write(self.folder, "clean.net", CLEAN)
        self.broken = write(self.folder, "broken.net", BROKEN)

    def test_01_broken_file_output_and_code_1(self):
        code, lines = run_checker(
            self.runner, build_args(state(input_file=str(self.broken))))
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(lines[0].startswith(f"{self.broken}:6: error E603 "),
                        lines)
        self.assertEqual(lines[1], "Итого: 1 ошибка, 0 предупреждений")

    def test_02_clean_file_code_0(self):
        self.assertEqual(
            run_checker(self.runner,
                        build_args(state(input_file=str(self.clean)))),
            (0, ["Итого: 0 ошибок, 0 предупреждений"]))

    def test_03_missing_file_code_3(self):
        code, lines = run_checker(self.runner,
                                  [str(self.folder / "нет.net")])
        self.assertEqual(code, 3)
        self.assertTrue(lines, "чекер должен объяснить, что не так")

    def test_04_unknown_option_code_2(self):
        code, lines = run_checker(self.runner, build_args(state(
            input_file=str(self.clean), extra_args="--no-such-option")))
        self.assertEqual(code, 2)
        self.assertIn("--no-such-option", lines[-1])

    def test_05_relative_path_from_foreign_folder(self):
        # Оболочку запустили не из корня и без PYTHONPATH: -m src.checker
        # всё равно находится, а относительный путь отсчитывается от
        # текущей папки, как у пользователя.
        from_foreign_folder(self, self.folder)
        code, lines = run_checker(self.runner, ["broken.net"])
        self.assertEqual(code, 1, lines)
        self.assertTrue(lines[0].startswith("broken.net:6: error E603 "),
                        lines)

    def test_06_second_run_is_refused_while_running(self):
        finished = QSignalSpy(self.runner.checkerFinished)
        self.assertTrue(self.runner.run_checker([str(self.clean)]))
        self.assertTrue(self.runner.is_checker_running())
        self.assertFalse(self.runner.run_checker([str(self.clean)]))
        self.assertTrue(finished.wait(WAIT_MS))
        self.assertFalse(self.runner.is_checker_running())
        self.assertEqual(finished.count(), 1)

    def test_07_dialog_shows_output_and_result(self):
        parent = QWidget()
        self.runner.open_checker_dialog(parent)
        _code, lines = run_checker(self.runner, [str(self.broken)])
        dialog = parent.findChild(CheckerDialog)
        output = dialog.findChild(QPlainTextEdit, "checker_output")
        self.assertEqual(output.toPlainText(), "\n".join(lines))
        result = dialog.findChild(QLabel, "checker_result").text()
        self.assertTrue(result.startswith("Найдены ошибки"), result)
        self.assertTrue(result.endswith("Код завершения: 1."), result)

    def test_08_editor_gets_document_from_foreign_folder(self):
        marker = self.folder / "editor.json"
        self.settings.set("paths/editor",
                          [sys.executable, "-c", FAKE_EDITOR, str(marker)])
        from_foreign_folder(self, self.folder)
        self.assertTrue(self.runner.run_editor("doc.net"))
        # Путь передаётся как есть; src найден через PYTHONPATH оболочки.
        self.assertEqual(wait_for_json(marker),
                         {"args": ["doc.net"], "src_found": True})

    def test_09_empty_document_means_no_argument(self):
        marker = self.folder / "editor.json"
        self.settings.set("paths/editor",
                          [sys.executable, "-c", FAKE_EDITOR, str(marker)])
        self.assertTrue(self.runner.run_editor(""))
        self.assertEqual(wait_for_json(marker)["args"], [])

    def test_10_editor_start_failure(self):
        self.settings.set("paths/editor", [str(self.folder / "нет-редактора")])
        failed = QSignalSpy(self.runner.failedToStart)
        self.assertFalse(self.runner.run_editor())
        self.assertEqual(failed.count(), 1)
        self.assertTrue(
            failed.at(0)[0].startswith("Не удалось запустить редактор"))


class MainWindowTests(TempFolderTest):
    def setUp(self):
        super().setUp()
        self.settings = settings(self.folder)
        self.runner = ProcessRunner(self.settings)
        self.window = MainWindow(self.settings, self.runner)

    def button(self, name):
        return self.window.findChild(QToolButton, name)

    def test_01_three_buttons_of_6_1(self):
        self.assertEqual(self.window.windowTitle(), "Нетлист")
        self.assertEqual(
            [self.button(name).accessibleName()
             for name in ("editor_button", "checker_button", "exit_button")],
            ["Редактор", "Чекер", "Выход"])

    def test_02_builtin_editor_can_cancel_application_exit(self):
        self.window.show()
        with mock.patch.object(sys, "frozen", True, create=True):
            self.button("editor_button").click()
        editor, = [w for w in APP.topLevelWidgets()
                   if isinstance(w, EditorMainWindow) and w.isVisible()]
        editor.canvas.draftChanged.emit()
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.Cancel) as prompt:
            try:
                self.button("exit_button").click()
                prompt.assert_called_once()
                self.assertTrue(self.window.isVisible())
                self.assertTrue(editor.isVisible())
            finally:
                prompt.return_value = QMessageBox.Discard
                self.button("exit_button").click()
                self.assertFalse(self.window.isVisible())
                self.assertFalse(editor.isVisible())

    def test_03_checker_button_opens_one_modeless_dialog(self):
        self.window.show()
        self.button("checker_button").click()
        self.button("checker_button").click()
        dialogs = self.window.findChildren(CheckerDialog)
        self.assertEqual(len(dialogs), 1)
        self.assertTrue(dialogs[0].isVisible())
        self.assertFalse(dialogs[0].isModal())

    def test_04_dialog_run_button_starts_checker(self):
        netlist = write(self.folder, "clean.net", CLEAN)
        self.button("checker_button").click()
        dialog = self.window.findChild(CheckerDialog)
        dialog.set_state(state(input_file=str(netlist)))
        finished = QSignalSpy(self.runner.checkerFinished)
        dialog.findChild(QPushButton, "run_button").click()
        self.assertTrue(finished.wait(WAIT_MS))
        self.assertEqual(finished.at(0)[0], 0)
        self.assertEqual(dialog.findChild(QLabel, "checker_result").text(),
                         "Ошибок нет (предупреждения могут присутствовать)."
                         " Код завершения: 0.")

    def test_05_exit_button_closes_and_keeps_geometry(self):
        self.window.resize(750, 480)
        self.window.show()
        self.button("exit_button").click()
        self.assertFalse(self.window.isVisible())
        again = MainWindow(settings(self.folder), self.runner)
        self.assertEqual(again.size(), QSize(750, 480))

    def test_06_exit_saves_form_of_open_dialog(self):
        # Пользователь не нажал «Закрыть» в диалоге, а сразу вышел.
        form = state(input_file="a.net", checks=["net"], max_errors=2)
        self.window.show()
        self.button("checker_button").click()
        self.window.findChild(CheckerDialog).set_state(form)
        self.button("exit_button").click()
        self.assertEqual(settings(self.folder).checker_dialog_state(), form)

    def test_07_launch_error_is_shown(self):
        self.settings.set("paths/editor", [str(self.folder / "нет-редактора")])
        self.button("editor_button").click()
        parent, title, text = self.critical.call_args.args
        self.assertEqual((parent, title), (self.window, "Ошибка запуска"))
        self.assertTrue(text.startswith("Не удалось запустить редактор"))


class CompactReport(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.successes = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes += 1


def main():
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(resultclass=CompactReport,
                                     verbosity=0)
    result = runner.run(suite)
    errors = len(result.errors) + len(result.failures)
    print("МОДУЛЬНЫЕ ТЕСТЫ")
    print("Модули: settings, checker_dialog, process_runner, main_window")
    print(f"\033[92mУСПЕШНО: {result.successes}\033[0m")
    print(f"\033[91mОШИБКИ: {errors}\033[0m")
    print(f"\033[93mПРОПУЩЕНО: {len(result.skipped)}\033[0m")
    print("ИТОГ: " + ("ВЫПОЛНЕННЫЕ ТЕСТЫ ПРОЙДЕНЫ"
                      if result.wasSuccessful() else "ЕСТЬ ОШИБКИ"))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
