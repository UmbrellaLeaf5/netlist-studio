#!/bin/sh
# Запуск без аргументов: usage и сообщение «не указан входной файл FILE» в stderr, код 2 (п. 6.3).
. "$(dirname "$0")/../common.sh"
checker
echo "exit code: $?"
