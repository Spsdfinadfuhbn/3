"""Интерфейс командной строки интерпретатора УВМ."""

import argparse
import sys

from .errors import UvmError
from .interpreter import DEFAULT_MEMORY_SIZE, run_program, write_dump

EXIT_OK = 0
EXIT_ERROR = 1
RANGE_SEPARATOR = ":"


def parse_range(text):
    """Разбирает диапазон адресов вида START:END (конец не входит)."""
    parts = text.split(RANGE_SEPARATOR)
    try:
        start, end = (int(part) for part in parts)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "диапазон должен иметь вид START:END, например 1000:1010"
        ) from error
    if start < 0 or start > end:
        raise argparse.ArgumentTypeError("нужно 0 <= START <= END")
    return start, end


def build_parser():
    """Описывает ключи командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        prog="uvm.vm_cli",
        description="Интерпретатор УВМ: выполняет двоичную программу.",
    )
    parser.add_argument(
        "-i", "--input", required=True, metavar="FILE",
        help="путь к двоичному файлу с программой",
    )
    parser.add_argument(
        "-d", "--dump", required=True, metavar="FILE",
        help="путь к CSV-файлу для дампа памяти",
    )
    parser.add_argument(
        "-r", "--range", required=True, type=parse_range,
        metavar="START:END", dest="address_range",
        help="диапазон адресов дампа, конец не включается",
    )
    parser.add_argument(
        "--memory-size", type=int, default=DEFAULT_MEMORY_SIZE,
        metavar="N", help="размер памяти в ячейках (по умолчанию 65536)",
    )
    return parser


def run(args):
    """Выполняет программу и сохраняет дамп памяти."""
    with open(args.input, "rb") as program_file:
        data = program_file.read()
    memory = run_program(data, args.memory_size)
    start, end = args.address_range
    write_dump(args.dump, memory.dump(start, end))


def main(argv=None):
    """Точка входа. Возвращает код завершения процесса."""
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except UvmError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка файла: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
