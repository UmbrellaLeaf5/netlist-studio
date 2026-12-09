#!/bin/sh
# Файл изменён вне редактора: история отброшена, предупреждение W702.
. "$(dirname "$0")/../common.sh"
editor input.net open add-inst main r2 prim resistor save close edit-outside open history
echo "exit code: $?"
