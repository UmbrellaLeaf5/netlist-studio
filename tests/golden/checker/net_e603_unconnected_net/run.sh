#!/bin/sh
# E603: цепь spare объявлена, но ни к одному пину не подключена; ждём E603 на строке «net spare», код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
