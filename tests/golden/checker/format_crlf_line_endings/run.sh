#!/bin/sh
# Концы строк CRLF читаются как LF (п. 1.1): нет E101 из-за '\r', единственная E501 стоит на строке 5, код 1.
# Вход создаётся здесь, в $GOLDEN_TMP: в файле из репозитория git может заменить CRLF на LF.
. "$(dirname "$0")/../common.sh"
printf '%s\r\n' \
    '# CRLF line endings' \
    'primitive res a b' \
    'block main' \
    'pin a1 n1' \
    'pin a2 -' \
    'net n1' \
    'inst r1 prim res' \
    'r1.a n1' \
    'r1.b n1' \
    'end' > "$GOLDEN_TMP/crlf.net"
cd "$GOLDEN_TMP" || exit 1
checker crlf.net
echo "exit code: $?"
