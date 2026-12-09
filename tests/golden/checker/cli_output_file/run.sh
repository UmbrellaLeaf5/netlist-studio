#!/bin/sh
# -o FILE: отчёт пишется в файл, stdout пуст (перед «exit code» ничего нет), код 1; затем печатаем сам файл.
. "$(dirname "$0")/../common.sh"
checker input.net -o "$GOLDEN_TMP/report.txt"
echo "exit code: $?"
echo "--- report.txt"
cat "$GOLDEN_TMP/report.txt"
