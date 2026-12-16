"""Тесты разбора YAML и сообщений об ошибках ассемблера."""

import pytest

from uvm.assembler import assemble, parse_program
from uvm.errors import AssemblerError
from uvm.isa import Command

VALID = [
    (
        "- load_const: {address: 47, value: 373}",
        [Command(4, {"B": 47, "C": 373})],
    ),
    (
        "- read: {dest: 780, ptr: 821, offset: 17}",
        [Command(24, {"B": 780, "C": 821, "D": 17})],
    ),
    (
        "- write: {src: 788, ptr: 710}",
        [Command(31, {"B": 788, "C": 710})],
    ),
    (
        "- abs: {offset: 5, src: 109, ptr: 693}",
        [Command(20, {"B": 5, "C": 109, "D": 693})],
    ),
    ("- load_const: {address: 0x2F, value: -5}",
     [Command(4, {"B": 47, "C": -5})]),
    ("# только комментарий\n", []),
    ("[]", []),
    ("", []),
]


@pytest.mark.parametrize("text, expected", VALID)
def test_parse_valid_programs(text, expected):
    """Корректные программы переводятся во внутреннее представление."""
    assert parse_program(text) == expected


def test_commands_keep_order():
    """Порядок команд сохраняется."""
    text = (
        "- write: {src: 1, ptr: 2}\n"
        "- load_const: {address: 3, value: 4}\n"
    )
    opcodes = [command.opcode for command in parse_program(text)]
    expected = [31, 4]
    assert opcodes == expected


def test_assemble_concatenates_commands():
    """Результат ассемблирования - конкатенация байтов команд."""
    text = (
        "- load_const: {address: 1, value: 1}\n"
        "- write: {src: 1, ptr: 2}\n"
    )
    expected_size = 6 + 7
    assert len(assemble(parse_program(text))) == expected_size


INVALID = [
    ("- nop: {}", "неизвестная команда"),
    ("- load_const: {address: 1}", "не хватает полей"),
    ("- load_const: {address: 1, value: 2, extra: 3}", "лишние поля"),
    ("- load_const: {address: 1, value: x}", "не целое"),
    ("- load_const: {address: 1, value: true}", "не целое"),
    ("- load_const: {address: 1, value: 1.5}", "не целое"),
    ("- load_const: {address: 1, value: 9000}", "вне диапазона"),
    ("- read: {dest: 1, ptr: 2, offset: 32}", "вне диапазона"),
    ("- load_const: [1, 2]", "ожидается словарь"),
    ("- load_const", "вида {команда: поля}"),
    ("- {a: 1, b: 2}", "вида {команда: поля}"),
    ("load_const: {address: 1, value: 2}", "списком команд"),
    ("- [unclosed", "ошибка YAML"),
]


@pytest.mark.parametrize("text, fragment", INVALID)
def test_parse_errors(text, fragment):
    """Некорректные программы вызывают AssemblerError."""
    with pytest.raises(AssemblerError, match=fragment):
        parse_program(text)


def test_error_mentions_command_number():
    """В сообщении об ошибке указан номер команды."""
    text = (
        "- load_const: {address: 1, value: 1}\n"
        "- nop: {}\n"
    )
    with pytest.raises(AssemblerError, match="команда №2"):
        parse_program(text)
