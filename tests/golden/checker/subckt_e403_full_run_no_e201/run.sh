#!/bin/sh
# Все проверки: sub на имя примитива даёт только E403, без E201 от hierarchy; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
