#!/bin/sh
# Аргументы из ini, написанного как Shell.conf: флаги true/false, список проверок через запятую, повреждённое поле - по умолчанию.
. "$(dirname "$0")/../common.sh"
shell args settings.ini
echo "exit code: $?"
