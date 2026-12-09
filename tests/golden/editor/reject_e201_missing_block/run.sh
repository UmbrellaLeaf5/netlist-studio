#!/bin/sh
# Подсхема ссылается на несуществующий блок: документ не принят (E201).
. "$(dirname "$0")/../common.sh"
editor input.net open
echo "exit code: $?"
