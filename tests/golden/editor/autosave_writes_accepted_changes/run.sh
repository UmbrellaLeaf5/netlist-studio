#!/bin/sh
# Автосохранение записывает принятое изменение в .net, схематик и историю.
. "$(dirname "$0")/../common.sh"
editor input.net open add-inst main r2 prim resistor autosave net files
echo "exit code: $?"
