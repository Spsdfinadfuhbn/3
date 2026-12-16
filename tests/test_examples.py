"""Тесты примеров: копирование массива, abs, вектор из 10 элементов."""

import pytest

from helpers import cells, execute, load_example

COPY_SOURCE = [11, -22, 33, -44, 55]


def test_copy_array():
    """Массив копируется с адреса 1000 на адрес 2000."""
    memory = execute(load_example("copy_array.yaml"))
    assert cells(memory, 2000, 2005) == COPY_SOURCE
    assert cells(memory, 1000, 1005) == COPY_SOURCE


def test_abs_demo():
    """abs над 5 значениями с записью в другой массив."""
    memory = execute(load_example("abs_demo.yaml"))
    expected = [5, 9, 0, 8192, 8191]
    assert cells(memory, 2000, 2005) == expected
    assert cells(memory, 1000, 1005) == [-5, 9, 0, -8192, 8191]


VECTORS = [
    (
        "vector_abs_1.yaml",
        [5, 3, 12, 0, 7, 1, 100, 100, 8191, 8192],
    ),
    (
        "vector_abs_2.yaml",
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    ),
    (
        "vector_abs_3.yaml",
        [0, 15, 15, 300, 300, 4096, 4096, 1, 1, 777],
    ),
]


@pytest.mark.parametrize("name, expected", VECTORS)
def test_vector_abs(name, expected):
    """abs поэлементно над вектором длины 10 меняет исходный вектор."""
    memory = execute(load_example(name))
    assert cells(memory, 1000, 1010) == expected
