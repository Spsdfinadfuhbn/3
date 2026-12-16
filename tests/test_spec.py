"""Тесты из спецификации УВМ (вариант 21): поля и байты команд."""

import pytest

from uvm.assembler import assemble, format_bytes, format_fields, parse_program
from uvm.codec import decode, encode
from uvm.isa import Command

from helpers import load_example

SPEC_CASES = [
    pytest.param(
        Command(4, {"B": 47, "C": 373}),
        bytes([0xE4, 0x05, 0x00, 0x50, 0x17, 0x00]),
        "A=4, B=47, C=373",
        id="load_const",
    ),
    pytest.param(
        Command(24, {"B": 780, "C": 821, "D": 17}),
        bytes([0x98, 0x61, 0x00, 0x50, 0x33, 0x00, 0x88]),
        "A=24, B=780, C=821, D=17",
        id="read",
    ),
    pytest.param(
        Command(31, {"B": 788, "C": 710}),
        bytes([0x9F, 0x62, 0x00, 0x60, 0x2C, 0x00, 0x00]),
        "A=31, B=788, C=710",
        id="write",
    ),
    pytest.param(
        Command(20, {"B": 5, "C": 109, "D": 693}),
        bytes([0xB4, 0xB4, 0x01, 0x00, 0x6A, 0x05, 0x00]),
        "A=20, B=5, C=109, D=693",
        id="abs",
    ),
]


@pytest.mark.parametrize("command, expected, text", SPEC_CASES)
def test_encode_matches_spec(command, expected, text):
    """Кодирование даёт байты из спецификации."""
    assert encode(command) == expected


@pytest.mark.parametrize("command, expected, text", SPEC_CASES)
def test_decode_matches_spec(command, expected, text):
    """Декодирование байтов спецификации даёт исходные поля."""
    assert decode(expected) == command


@pytest.mark.parametrize("command, expected, text", SPEC_CASES)
def test_fields_format_matches_spec(command, expected, text):
    """Поля форматируются как в тестах спецификации."""
    assert format_fields(command) == text


def test_bytes_format_matches_spec():
    """Байты форматируются как в спецификации: 0xE4, 0x05, ..."""
    data = bytes([0xE4, 0x05, 0x00, 0x50, 0x17, 0x00])
    expected = "0xE4, 0x05, 0x00, 0x50, 0x17, 0x00"
    assert format_bytes(data) == expected


def test_spec_example_file_gives_all_spec_bytes():
    """Файл spec_tests.yaml транслируется во все байты спецификации."""
    commands = parse_program(load_example("spec_tests.yaml"))
    expected = b"".join(case.values[1] for case in SPEC_CASES)
    assert assemble(commands) == expected
