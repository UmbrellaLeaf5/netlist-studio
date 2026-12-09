#!/bin/sh
# История правок сохраняется между запусками: после повторного открытия можно отменить.
. "$(dirname "$0")/../common.sh"
editor input.net open add-inst main r2 prim resistor save close open history
echo "exit code: $?"
