"""Вспомогательные функции для тестов."""

from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load_example(name):
    """Читает текст примера программы из папки examples."""
    return (EXAMPLES / name).read_text(encoding="utf-8")


def execute(source):
    """Ассемблирует текст программы и выполняет её, возвращая память."""
    from uvm.assembler import assemble, parse_program
    from uvm.interpreter import run_program

    return run_program(assemble(parse_program(source)))


def cells(memory, start, end):
    """Возвращает значения ячеек диапазона [start, end) списком."""
    return [value for _, value in memory.dump(start, end)]
