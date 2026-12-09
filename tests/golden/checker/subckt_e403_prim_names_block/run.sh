#!/bin/sh
# E403: u1 объявлен как prim, а gate это блок; ждём одну E403 на строке inst, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
