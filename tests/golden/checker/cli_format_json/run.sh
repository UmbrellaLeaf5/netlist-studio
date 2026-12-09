#!/bin/sh
# -f json (п. 6.3): одна ошибка и два предупреждения в одном объекте {"file", "errors", "warnings", "diagnostics"}, диагностики по строкам, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -f json
echo "exit code: $?"
