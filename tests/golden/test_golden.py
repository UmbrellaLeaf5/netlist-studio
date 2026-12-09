"""Эталонные тесты командной строки в общем прогоне тестов.

Каждая папка tests/golden/<программа>/<тест> — отдельный подтест:
её командный файл запускается так же, как его запускает
tests/golden/run_golden.py, а вывод сравнивается с expected.out.

Запуск из корня репозитория:
    python -m pytest tests/golden
    python -m unittest tests.golden.test_golden
"""

from __future__ import annotations

import unittest

from tests.golden import run_golden


class GoldenTest(unittest.TestCase):
    def test_every_case_prints_its_expected_output(self):
        cases = run_golden.find_cases()
        self.assertTrue(cases, "в tests/golden нет ни одного теста")
        for result in run_golden.run_cases(cases):
            with self.subTest(case=result.name):
                self.assertTrue(
                    result.ok,
                    f"вывод {result.name}/run.* расходится с expected.out:\n{result.diff()}")


if __name__ == "__main__":
    unittest.main()
