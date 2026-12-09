#!/bin/sh
# Незакрытая кавычка в доп. аргументах: чекер не запускается, сообщение по-русски, код драйвера 1.
. "$(dirname "$0")/../common.sh"
shell args state.json
echo "exit code: $?"
