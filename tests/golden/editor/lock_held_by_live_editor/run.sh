#!/bin/sh
# Файл держит работающий редактор: открыть нельзя, блокировка чужая и остаётся.
. "$(dirname "$0")/../common.sh"
editor input.net other-open open lock
echo "exit code: $?"
