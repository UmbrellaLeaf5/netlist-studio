#!/bin/sh
# Цикл a -> b -> a: документ не принят (E301), блокировка снята.
. "$(dirname "$0")/../common.sh"
editor input.net open lock
echo "exit code: $?"
