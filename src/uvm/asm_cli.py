"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys

from .assembler import assemble, format_bytes, format_fields, parse_program
from .codec import encode
from .errors import UvmError

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def build_parser():
    """Описывает ключи командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        prog="uvm.asm_cli",
        description="Ассемблер УВМ: YAML-программа -> двоичный файл.",
    )
    parser.add_argument(
        "-i", "--input", required=True, metavar="FILE",
        help="путь к исходному файлу с программой (YAML)",
    )
    parser.add_argument(
        "-o", "--output", required=True, metavar="FILE",
        help="путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести поля и байты команд",
    )
    return parser


def print_test_report(commands):
    """Печатает для каждой команды поля и байты, как в спецификации."""
    for command in commands:
        print(format_fields(command))
        print(format_bytes(encode(command)))


def run(args):
    """Ассемблирует программу, пишет файл и печатает отчёт."""
    with open(args.input, encoding=ENCODING) as source_file:
        text = source_file.read()
    commands = parse_program(text)
    data = assemble(commands)
    with open(args.output, "wb") as target_file:
        target_file.write(data)
    if args.test:
        print_test_report(commands)
    print(f"Размер двоичного файла: {len(data)} байт")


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
