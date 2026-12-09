#!/bin/sh
# E403: g1 объявлен как sub, а AND это примитив; ждём одну E403 на строке inst, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
