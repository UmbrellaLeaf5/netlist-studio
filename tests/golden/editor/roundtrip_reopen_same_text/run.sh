#!/bin/sh
# Повторное открытие сохранённого файла и сохранение дают тот же текст.
. "$(dirname "$0")/../common.sh"
editor input.net open save net close open save net
echo "exit code: $?"
