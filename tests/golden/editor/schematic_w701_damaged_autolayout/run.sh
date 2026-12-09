#!/bin/sh
# Повреждённый JSON схематика: предупреждение W701 и авторазмещение.
. "$(dirname "$0")/../common.sh"
editor input.net open layout
echo "exit code: $?"
