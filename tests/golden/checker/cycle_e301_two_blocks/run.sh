#!/bin/sh
# Цикл block1 -> block2 -> block1 из примера п. 4.5: текст E301 дословно как там, ошибка на строке inst y; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
