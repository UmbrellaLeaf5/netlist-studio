#!/bin/sh
# Блокировку оставил упавший редактор: после согласия она снимается (force_unlock), файл открыт.
. "$(dirname "$0")/../common.sh"
editor input.net other-crash answer yes open lock
echo "exit code: $?"
