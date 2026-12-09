#!/bin/sh
# Неверное имя блока даёт одну E102 на строке block, без E104 на строках блока и E106 на end; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
