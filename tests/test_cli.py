"""Тесты интерфейсов командной строки ассемблера и интерпретатора."""

import argparse
import csv

import pytest

from uvm import asm_cli, vm_cli

from helpers import EXAMPLES

SPEC_SIZE = 27


def assemble_file(tmp_path, name, extra=()):
    """Запускает ассемблер на примере и возвращает код и путь вывода."""
    target = tmp_path / "program.bin"
    args = ["-i", str(EXAMPLES / name), "-o", str(target), *extra]
    return asm_cli.main(args), target


def test_asm_writes_binary_and_prints_size(tmp_path, capsys):
    """Ассемблер пишет файл и печатает его размер в байтах."""
    code, target = assemble_file(tmp_path, "spec_tests.yaml")
    assert code == asm_cli.EXIT_OK
    assert target.stat().st_size == SPEC_SIZE
    assert f"{SPEC_SIZE} байт" in capsys.readouterr().out


def test_asm_test_mode_prints_fields_and_bytes(tmp_path, capsys):
    """В режиме тестирования печатаются поля и байты команд."""
    assemble_file(tmp_path, "spec_tests.yaml", extra=["--test"])
    out = capsys.readouterr().out
    assert "A=4, B=47, C=373" in out
    assert "0xE4, 0x05, 0x00, 0x50, 0x17, 0x00" in out
    assert "0xB4, 0xB4, 0x01, 0x00, 0x6A, 0x05, 0x00" in out


def test_asm_without_test_mode_hides_commands(tmp_path, capsys):
    """Без режима тестирования команды не печатаются."""
    assemble_file(tmp_path, "spec_tests.yaml")
    assert "0xE4" not in capsys.readouterr().out


def test_asm_reports_assembler_error(tmp_path, capsys):
    """Ошибка в программе даёт код 1 и сообщение в stderr."""
    source = tmp_path / "bad.yaml"
    source.write_text("- nop: {}", encoding="utf-8")
    args = ["-i", str(source), "-o", str(tmp_path / "o.bin")]
    assert asm_cli.main(args) == asm_cli.EXIT_ERROR
    assert "неизвестная команда" in capsys.readouterr().err


def test_asm_missing_input(tmp_path, capsys):
    """Отсутствующий входной файл даёт понятную ошибку."""
    args = ["-i", str(tmp_path / "no.yaml"), "-o", str(tmp_path / "o.bin")]
    assert asm_cli.main(args) == asm_cli.EXIT_ERROR
    assert "Ошибка файла" in capsys.readouterr().err


def run_vm(tmp_path, example, address_range):
    """Ассемблирует пример, запускает интерпретатор, читает CSV-дамп."""
    _, program = assemble_file(tmp_path, example)
    dump = tmp_path / "dump.csv"
    args = ["-i", str(program), "-d", str(dump), "-r", address_range]
    assert vm_cli.main(args) == vm_cli.EXIT_OK
    with open(dump, encoding="utf-8", newline="") as dump_file:
        return list(csv.reader(dump_file))


def test_vm_dump_is_csv_with_header(tmp_path):
    """Дамп - CSV с заголовком address,value и нужным диапазоном."""
    rows = run_vm(tmp_path, "vector_abs_2.yaml", "1000:1003")
    expected = [
        ["address", "value"],
        ["1000", "1"],
        ["1001", "2"],
        ["1002", "3"],
    ]
    assert rows == expected


def test_vm_dump_of_copied_array(tmp_path):
    """Дамп показывает скопированный массив с отрицательными числами."""
    rows = run_vm(tmp_path, "copy_array.yaml", "2000:2005")
    values = [row[1] for row in rows[1:]]
    assert values == ["11", "-22", "33", "-44", "55"]


RANGES = [("1000:1010", (1000, 1010)), ("0:0", (0, 0)), ("5:6", (5, 6))]


@pytest.mark.parametrize("text, expected", RANGES)
def test_parse_range(text, expected):
    """Диапазон START:END разбирается в пару чисел."""
    assert vm_cli.parse_range(text) == expected


BAD_RANGES = ["1000", "a:b", "1:2:3", "10:5", "-1:5", ""]


@pytest.mark.parametrize("text", BAD_RANGES)
def test_parse_range_errors(text):
    """Некорректный диапазон отвергается."""
    with pytest.raises(argparse.ArgumentTypeError):
        vm_cli.parse_range(text)


def test_vm_error_exit_code(tmp_path, capsys):
    """Ошибка выполнения даёт код 1 и сообщение в stderr."""
    program = tmp_path / "bad.bin"
    program.write_bytes(bytes([0x01, 0x00]))
    args = ["-i", str(program), "-d", str(tmp_path / "d.csv"),
            "-r", "0:1"]
    assert vm_cli.main(args) == vm_cli.EXIT_ERROR
    assert "неизвестный код" in capsys.readouterr().err
