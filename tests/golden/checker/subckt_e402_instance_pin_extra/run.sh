#!/bin/sh
# E402: у g1 лишний пин c, которого нет в примитиве AND; ждём E402 на строке g1.c, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
