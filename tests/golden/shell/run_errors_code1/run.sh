#!/bin/sh
# Настоящий чекер через ProcessRunner.run_checker: вывод с ошибками в окне диалога, код 1, итог «Найдены ошибки».
. "$(dirname "$0")/../common.sh"
shell run state.json
echo "exit code: $?"
