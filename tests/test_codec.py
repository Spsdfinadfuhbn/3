"""Тесты кодека: границы полей, знаковая константа, ошибки."""

import pytest

from uvm.codec import command_size, decode, encode
from uvm.errors import AssemblerError, MachineError
from uvm.isa import Command

CONSTANTS = [0, 1, -1, 8191, -8192, 373]


@pytest.mark.parametrize("value", CONSTANTS)
def test_constant_round_trip(value):
    """Знаковая 14-битная константа восстанавливается после кодека."""
    command = Command(4, {"B": 10, "C": value})
    assert decode(encode(command)) == command


BAD_COMMANDS = [
    Command(4, {"B": 10, "C": 8192}),
    Command(4, {"B": 10, "C": -8193}),
    Command(4, {"B": 1 << 23, "C": 0}),
    Command(4, {"B": -1, "C": 0}),
    Command(24, {"B": 0, "C": 0, "D": 32}),
    Command(20, {"B": 32, "C": 0, "D": 0}),
    Command(31, {"B": 0, "C": 1 << 23}),
]


@pytest.mark.parametrize("command", BAD_COMMANDS)
def test_out_of_range_field_rejected(command):
    """Значение, не помещающееся в поле, вызывает ошибку."""
    with pytest.raises(AssemblerError, match="вне диапазона"):
        encode(command)


MAX_COMMANDS = [
    Command(24, {"B": (1 << 23) - 1, "C": (1 << 23) - 1, "D": 31}),
    Command(20, {"B": 31, "C": (1 << 23) - 1, "D": (1 << 23) - 1}),
    Command(31, {"B": (1 << 23) - 1, "C": (1 << 23) - 1}),
]


@pytest.mark.parametrize("command", MAX_COMMANDS)
def test_maximum_fields_round_trip(command):
    """Максимальные значения полей не портят соседние поля."""
    assert decode(encode(command)) == command


SIZES = [(4, 6), (24, 7), (31, 7), (20, 7)]


@pytest.mark.parametrize("opcode, size", SIZES)
def test_command_size(opcode, size):
    """Размер команды определяется по коду операции."""
    assert command_size(opcode) == size


def test_command_size_ignores_high_bits():
    """Старшие биты первого байта относятся к полю B, а не к A."""
    first_byte = 0xE4
    assert command_size(first_byte) == command_size(4)


DECODE_ERRORS = [
    (b"", "пустой"),
    (b"\x01", "неизвестный код"),
    (bytes([0xE4, 0x05]), "обрезана"),
]


@pytest.mark.parametrize("data, fragment", DECODE_ERRORS)
def test_decode_errors(data, fragment):
    """Некорректные байты вызывают понятную ошибку."""
    with pytest.raises(MachineError, match=fragment):
        decode(data)
