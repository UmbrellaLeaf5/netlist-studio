#!/bin/sh
# Верный JSON с неверными значениями в .sch.json: документ открыт, объекты разложены автоматически.
. "$(dirname "$0")/../common.sh"
editor input.net open layout
echo "exit code: $?"
