#!/bin/sh
# Блок leaf включает сам себя: одна E301, путь от main через инстансы до замыкающего again (leaf); код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
