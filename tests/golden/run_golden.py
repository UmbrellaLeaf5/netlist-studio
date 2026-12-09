"""Прогон эталонных тестов командной строки (папка tests/golden).

Эталонный тест — папка с файлом ``expected.out``. В ней лежат:

* входные файлы (``input.net``, библиотека примитивов и т. п.);
* командные файлы ``run.sh`` (Linux) и ``run.bat`` (Windows), которые
  вызывают программу из командной строки ровно так, как это сделал бы
  пользователь, и в конце печатают код выхода;
* ``expected.out`` — эталонный вывод: stdout и stderr вместе.

Прогонщик запускает командный файл текущей платформы из папки теста и
сравнивает вывод с эталоном. Концы строк приводятся к LF, поэтому один
эталон годится для обеих платформ.

Запуск из корня репозитория:

    python tests/golden/run_golden.py                  # все тесты
    python tests/golden/run_golden.py checker/pin_     # имя содержит подстроку
    python tests/golden/run_golden.py --checker dist/netlist-studio/netlist-checker checker/
    python tests/golden/run_golden.py --update checker/pin_e501_block_pin

``--checker`` подставляет собранный исполняемый файл чекера вместо
``python -m src.checker``. ``--update`` записывает фактический вывод в
``expected.out``. Так создаётся эталон нового теста: сначала пустой
``expected.out``, затем ``--update``. Записанный эталон нужно проверить
вручную по docs/interfaces.md.

Код выхода: 0 — все тесты совпали с эталоном, 1 — есть расхождения,
2 — не найдено ни одного теста.
"""

from __future__ import annotations

import argparse
import difflib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

GOLDEN_DIR = Path(__file__).resolve().parent
EXPECTED = "expected.out"
TIMEOUT_S = 120  # на один тест; редактор и оболочка поднимают Qt


@dataclass(frozen=True)
class CaseResult:
    """Итог одного теста: эталон и фактический вывод, уже без CRLF."""

    name: str
    expected: str
    actual: str

    @property
    def ok(self) -> bool:
        return self.expected == self.actual

    def diff(self) -> str:
        lines = difflib.unified_diff(
            self.expected.splitlines(keepends=True),
            self.actual.splitlines(keepends=True),
            f"{self.name}/{EXPECTED}", "фактический вывод", n=2)
        return "".join(lines)


def case_name(case: Path) -> str:
    """Имя теста — путь его папки относительно tests/golden."""
    return case.relative_to(GOLDEN_DIR).as_posix()


def find_cases(patterns: Sequence[str] = ()) -> list[Path]:
    """Папки тестов в алфавитном порядке; фильтр — подстроки имени."""
    cases = sorted(path.parent for path in GOLDEN_DIR.rglob(EXPECTED))
    if patterns:
        cases = [case for case in cases
                 if any(pattern in case_name(case) for pattern in patterns)]
    return cases


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def command(case: Path) -> list[str]:
    """Командный файл текущей платформы; запускается из папки теста."""
    if os.name == "nt":
        return ["cmd", "/d", "/c", "run.bat"]
    return ["sh", "run.sh"]


def environment(tmp: Path, checker: str | None = None) -> dict[str, str]:
    """Окружение теста: тот же Python, без окна и без настроек пользователя.

    GOLDEN_TMP — личная временная папка теста. Туда тест пишет всё, что
    создаёт (отчёты ``-o``, сохранённые редактором файлы, ini-файлы
    QSettings), чтобы папки тестов оставались чистыми, а параллельные
    тесты не мешали друг другу.
    """
    env = dict(os.environ)
    env.pop("CHECKER", None)
    env.update(
        PYTHON=sys.executable,
        PYTHONIOENCODING="utf-8",
        PYTHONUNBUFFERED="1",       # stdout и stderr не перемешиваются
        PYTHONDONTWRITEBYTECODE="1",
        COLUMNS="80",               # ширина справки argparse
        GOLDEN_TMP=str(tmp),
        XDG_CONFIG_HOME=str(tmp / "config"),
    )
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    if checker:
        env["CHECKER"] = checker
    return env


def run_case(case: Path, checker: str | None = None) -> CaseResult:
    """Запустить командный файл теста и сравнить вывод с эталоном."""
    expected = normalize((case / EXPECTED).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="golden-") as tmp:
        try:
            proc = subprocess.run(
                command(case), cwd=case, env=environment(Path(tmp), checker),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                timeout=TIMEOUT_S)
            output = proc.stdout
        except subprocess.TimeoutExpired as exc:
            output = (exc.stdout or b"") + f"\n<тест не завершился за {TIMEOUT_S} с>\n".encode()
    actual = normalize(output.decode("utf-8", errors="replace"))
    return CaseResult(case_name(case), expected, actual)


def run_cases(cases: Sequence[Path], checker: str | None = None) -> list[CaseResult]:
    """Тесты независимы, поэтому идут параллельно; порядок итогов — как у cases."""
    workers = min(len(cases), os.cpu_count() or 1) or 1
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda case: run_case(case, checker), cases))


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python tests/golden/run_golden.py",
        description="Прогон эталонных тестов командной строки из tests/golden.")
    parser.add_argument("patterns", nargs="*", metavar="ИМЯ",
                        help="подстрока имени теста, например checker/pin_")
    parser.add_argument("--checker", metavar="EXE",
                        help="собранный чекер вместо python -m src.checker")
    parser.add_argument("--update", action="store_true",
                        help="записать фактический вывод в expected.out")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    checker = str(Path(args.checker).resolve()) if args.checker else None
    cases = find_cases(args.patterns)
    if not cases:
        print("Не найдено ни одного теста.", file=sys.stderr)
        return 2
    failed = 0
    for case, result in zip(cases, run_cases(cases, checker)):
        if result.ok:
            print(f"ok    {result.name}")
        elif args.update:
            (case / EXPECTED).write_text(result.actual, encoding="utf-8", newline="\n")
            print(f"эталон обновлён  {result.name}")
        else:
            failed += 1
            print(f"FAIL  {result.name}")
            print(result.diff())
    print(f"Итого: тестов {len(cases)}, расхождений с эталоном {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
