#!/bin/sh
# JSON-отчёт содержит Diagnostic.to_dict() полностью (п. 2.1, п. 6.3): все семь полей, код 1.
# severity выводится строкой, loc — вложенным словарём, отсутствующий block — null, а не пропуск.
. "$(dirname "$0")/../common.sh"
checker input.net --format json
echo "exit code: $?"
