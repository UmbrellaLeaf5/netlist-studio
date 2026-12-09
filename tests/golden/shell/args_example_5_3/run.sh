#!/bin/sh
# Пример п. 5.3: build_args даёт ровно [файл, --checks, hierarchy,pin, --primitives, lib, --format, text, -W].
. "$(dirname "$0")/../common.sh"
shell args state.json
echo "exit code: $?"
