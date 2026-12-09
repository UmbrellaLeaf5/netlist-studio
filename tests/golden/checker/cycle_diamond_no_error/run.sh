#!/bin/sh
# Ромб: cell входит в main по двум путям (через left и right) и дважды в right — это не цикл, ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
