#!/bin/sh
# Чистый нетлист (пример 1 из ТЗ): чекер печатает только итог, код 0, итог диалога «Ошибок нет».
. "$(dirname "$0")/../common.sh"
shell run state.json
echo "exit code: $?"
