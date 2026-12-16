"""Тесты памяти и интерпретатора: все команды и ошибки."""

import pytest

from uvm.assembler import assemble, parse_program
from uvm.errors import MachineError
from uvm.interpreter import Machine, Memory, run_program

from helpers import cells, execute

CONSTANTS = [0, 373, -1, -8192, 8191]


@pytest.mark.parametrize("value", CONSTANTS)
def test_load_const(value):
    """load_const записывает константу по адресу."""
    memory = execute(f"- load_const: {{address: 1000, value: {value}}}")
    assert memory.read(1000) == value


def test_read_uses_pointer_and_offset():
    """read: mem[dest] = mem[mem[ptr] + offset]."""
    source = (
        "- load_const: {address: 1000, value: 1500}\n"
        "- load_const: {address: 1503, value: 99}\n"
        "- read: {dest: 1100, ptr: 1000, offset: 3}\n"
    )
    expected = 99
    assert execute(source).read(1100) == expected


def test_write_uses_pointer():
    """write: mem[mem[ptr]] = mem[src]."""
    source = (
        "- load_const: {address: 1000, value: 2000}\n"
        "- load_const: {address: 1001, value: 77}\n"
        "- write: {src: 1001, ptr: 1000}\n"
    )
    expected = 77
    assert execute(source).read(2000) == expected


ABS_CASES = [(5, 5), (-5, 5), (0, 0), (-8192, 8192), (8191, 8191)]


@pytest.mark.parametrize("value, expected", ABS_CASES)
def test_abs(value, expected):
    """abs: mem[mem[ptr] + offset] = abs(mem[src])."""
    source = (
        f"- load_const: {{address: 1000, value: {value}}}\n"
        "- load_const: {address: 500, value: 2000}\n"
        "- abs: {offset: 3, src: 1000, ptr: 500}\n"
    )
    assert execute(source).read(2003) == expected


def test_abs_keeps_source_value():
    """abs не изменяет исходную ячейку."""
    source = (
        "- load_const: {address: 1000, value: -9}\n"
        "- load_const: {address: 500, value: 2000}\n"
        "- abs: {offset: 0, src: 1000, ptr: 500}\n"
    )
    expected = -9
    assert execute(source).read(1000) == expected


def test_program_is_loaded_into_shared_memory():
    """Код программы лежит в той же памяти, что и данные."""
    memory = run_program(bytes([0xE4, 0x05, 0x00, 0x50, 0x17, 0x00]))
    assert cells(memory, 0, 2) == [0xE4, 0x05]


def test_empty_program_does_nothing():
    """Пустая программа выполняется без ошибок."""
    assert run_program(b"").read(0) == 0


MEMORY_ERRORS = [
    "- load_const: {address: 70000, value: 1}",
    (
        "- load_const: {address: 1000, value: -1}\n"
        "- read: {dest: 1001, ptr: 1000, offset: 0}"
    ),
]


@pytest.mark.parametrize("source", MEMORY_ERRORS)
def test_address_out_of_memory(source):
    """Обращение за пределы памяти вызывает MachineError."""
    with pytest.raises(MachineError, match="вне памяти"):
        execute(source)


def test_unknown_opcode():
    """Неизвестный код операции останавливает интерпретатор."""
    with pytest.raises(MachineError, match="неизвестный код"):
        run_program(bytes([0x01, 0x00]))


def test_truncated_command():
    """Обрезанная команда в конце файла вызывает ошибку."""
    with pytest.raises(MachineError, match="выходит за пределы"):
        run_program(bytes([0xE4, 0x05]))


def test_program_larger_than_memory():
    """Слишком большая программа не загружается."""
    with pytest.raises(MachineError, match="не помещается"):
        run_program(bytes(10), memory_size=5)


def test_corrupted_code_detected():
    """Если данные затёрли код значением не-байтом, выдаётся ошибка."""
    memory = Memory(16)
    memory.cells[0] = 1000
    with pytest.raises(MachineError, match="испорчен"):
        Machine(memory, 6).step()


DUMP_ERRORS = [(5, 3), (0, 100000), (100000, 100001)]


@pytest.mark.parametrize("start, end", DUMP_ERRORS)
def test_dump_range_errors(start, end):
    """Неверный диапазон дампа вызывает ошибку."""
    with pytest.raises(MachineError):
        Memory(100).dump(start, end)


def test_dump_excludes_end():
    """Дамп включает начало диапазона и не включает конец."""
    memory = Memory(10)
    memory.write(2, 7)
    expected = [(1, 0), (2, 7)]
    assert memory.dump(1, 3) == expected


def test_small_memory_limits_addresses():
    """Размер памяти ограничивает допустимые адреса программы."""
    source = "- load_const: {address: 1500, value: 1}"
    data = assemble(parse_program(source))
    with pytest.raises(MachineError, match="вне памяти"):
        run_program(data, memory_size=1000)
