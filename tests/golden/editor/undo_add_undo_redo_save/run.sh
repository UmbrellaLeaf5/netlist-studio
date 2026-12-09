#!/bin/sh
# Правка командами: добавить блок и инстанс, отменить оба, повторить один, сохранить.
. "$(dirname "$0")/../common.sh"
editor input.net open add-block amp add-inst main r2 prim resistor undo undo redo save net history
echo "exit code: $?"
