#!/bin/sh
# Запуск: ./run.sh asm ... | ./run.sh vm ...
DIR="$(cd "$(dirname "$0")" && pwd)"
MODE="$1"
shift
case "$MODE" in
  asm) exec env PYTHONPATH="$DIR/src" python3 -m uvm.asm_cli "$@" ;;
  vm) exec env PYTHONPATH="$DIR/src" python3 -m uvm.vm_cli "$@" ;;
  *) echo "Использование: $0 asm|vm [ключи]" >&2; exit 1 ;;
esac
