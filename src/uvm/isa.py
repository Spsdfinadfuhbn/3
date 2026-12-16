"""Описание архитектуры команд УВМ (вариант 21)."""

from dataclasses import dataclass
from typing import Dict, Tuple

OPCODE_WIDTH = 5
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
BYTE_ORDER = "little"
ADDRESS_WIDTH = 23
OFFSET_WIDTH = 5
CONSTANT_WIDTH = 14
FIELD_SHIFT_START = OPCODE_WIDTH


@dataclass(frozen=True)
class FieldSpec:
    """Поле команды: буква, имя в YAML, позиция и размер в битах."""

    letter: str
    key: str
    shift: int
    width: int
    signed: bool = False


@dataclass(frozen=True)
class CommandSpec:
    """Формат команды: имя, код операции A, размер в байтах, поля."""

    name: str
    opcode: int
    size: int
    fields: Tuple[FieldSpec, ...]


@dataclass(frozen=True)
class Command:
    """Внутреннее представление команды: код A и значения полей."""

    opcode: int
    fields: Dict[str, int]


LOAD_CONST = CommandSpec(
    name="load_const",
    opcode=4,
    size=6,
    fields=(
        FieldSpec("B", "address", 5, ADDRESS_WIDTH),
        FieldSpec("C", "value", 28, CONSTANT_WIDTH, signed=True),
    ),
)

READ = CommandSpec(
    name="read",
    opcode=24,
    size=7,
    fields=(
        FieldSpec("B", "dest", 5, ADDRESS_WIDTH),
        FieldSpec("C", "ptr", 28, ADDRESS_WIDTH),
        FieldSpec("D", "offset", 51, OFFSET_WIDTH),
    ),
)

WRITE = CommandSpec(
    name="write",
    opcode=31,
    size=7,
    fields=(
        FieldSpec("B", "src", 5, ADDRESS_WIDTH),
        FieldSpec("C", "ptr", 28, ADDRESS_WIDTH),
    ),
)

ABS = CommandSpec(
    name="abs",
    opcode=20,
    size=7,
    fields=(
        FieldSpec("B", "offset", 5, OFFSET_WIDTH),
        FieldSpec("C", "src", 10, ADDRESS_WIDTH),
        FieldSpec("D", "ptr", 33, ADDRESS_WIDTH),
    ),
)

ALL_SPECS = (LOAD_CONST, READ, WRITE, ABS)
SPECS_BY_NAME = {spec.name: spec for spec in ALL_SPECS}
SPECS_BY_OPCODE = {spec.opcode: spec for spec in ALL_SPECS}


def field_bounds(field):
    """Возвращает допустимые границы значения поля (минимум, максимум)."""
    if field.signed:
        half = 1 << (field.width - 1)
        return -half, half - 1
    return 0, (1 << field.width) - 1
