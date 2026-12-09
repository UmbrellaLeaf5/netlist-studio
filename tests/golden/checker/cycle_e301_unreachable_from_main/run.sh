#!/bin/sh
# Цикл x -> y -> x не достижим из main, но всё равно E301; путь начинается с блока x (минимального по имени). Только -c cycle: W206 для x и y выдаёт hierarchy; код 1.
. "$(dirname "$0")/../common.sh"
checker -c cycle input.net
echo "exit code: $?"
