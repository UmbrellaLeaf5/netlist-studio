#!/bin/sh
# --checks pin,net: только E501 (pin) и E603 (net); E201 нет, потому что проверка hierarchy не запускалась, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net --checks pin,net
echo "exit code: $?"
