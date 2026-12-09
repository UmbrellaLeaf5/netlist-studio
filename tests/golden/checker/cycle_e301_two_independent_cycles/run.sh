#!/bin/sh
# Два независимых цикла (a <-> b и петля c): по одной E301 на каждый, по порядку блоков; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
