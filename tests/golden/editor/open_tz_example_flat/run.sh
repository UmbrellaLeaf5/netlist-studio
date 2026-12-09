#!/bin/sh
# Пример 1 из ТЗ (плоский): документ принят, сохранённый текст — по п. 2.3.
. "$(dirname "$0")/../common.sh"
editor input.net open save net
echo "exit code: $?"
