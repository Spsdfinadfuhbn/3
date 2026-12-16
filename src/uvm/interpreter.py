"""Модель памяти и интерпретатор УВМ."""

import csv

from .codec import command_size, decode
from .errors import MachineError
from .isa import ABS, LOAD_CONST, READ, WRITE

DEFAULT_MEMORY_SIZE = 1 << 16
BYTE_LIMIT = 256
CSV_HEADER = ("address", "value")
ENCODING = "utf-8"


class Memory:
    """Единая память команд и данных: массив целочисленных ячеек."""

    def __init__(self, size=DEFAULT_MEMORY_SIZE):
        """Создаёт память заданного размера, заполненную нулями."""
        self.cells = [0] * size

    def check(self, address):
        """Проверяет, что адрес лежит внутри памяти."""
        if not 0 <= address < len(self.cells):
            raise MachineError(
                f"адрес {address} вне памяти (размер {len(self.cells)})"
            )

    def read(self, address):
        """Читает значение ячейки по адресу."""
        self.check(address)
        return self.cells[address]

    def write(self, address, value):
        """Записывает значение в ячейку по адресу."""
        self.check(address)
        self.cells[address] = value

    def load(self, data, start=0):
        """Загружает байты программы в память начиная с адреса."""
        if start + len(data) > len(self.cells):
            raise MachineError("программа не помещается в память")
        for offset, byte in enumerate(data):
            self.cells[start + offset] = byte

    def fetch(self, address, count):
        """Читает count ячеек как байты машинного кода."""
        self.check(address)
        self.check(address + count - 1)
        cells = self.cells[address:address + count]
        if any(not 0 <= cell < BYTE_LIMIT for cell in cells):
            raise MachineError(f"по адресу {address} испорчен код команды")
        return bytes(cells)

    def dump(self, start, end):
        """Возвращает пары (адрес, значение) для диапазона [start, end)."""
        if start > end:
            raise MachineError("начало диапазона больше конца")
        self.check(start)
        if end > len(self.cells):
            raise MachineError(f"конец диапазона {end} вне памяти")
        return [(addr, self.cells[addr]) for addr in range(start, end)]


class Machine:
    """Цикл интерпретации: выбор, декодирование, выполнение команд."""

    def __init__(self, memory, code_size):
        """Запоминает память и размер загруженной программы."""
        self.memory = memory
        self.code_size = code_size
        self.pc = 0
        self.handlers = {
            LOAD_CONST.opcode: self.op_load_const,
            READ.opcode: self.op_read,
            WRITE.opcode: self.op_write,
            ABS.opcode: self.op_abs,
        }

    def op_load_const(self, fields):
        """Записывает константу C в ячейку по адресу B."""
        self.memory.write(fields["B"], fields["C"])

    def op_read(self, fields):
        """mem[B] = mem[mem[C] + D]."""
        base = self.memory.read(fields["C"])
        self.memory.write(fields["B"], self.memory.read(base + fields["D"]))

    def op_write(self, fields):
        """mem[mem[C]] = mem[B]."""
        value = self.memory.read(fields["B"])
        self.memory.write(self.memory.read(fields["C"]), value)

    def op_abs(self, fields):
        """mem[mem[D] + B] = abs(mem[C])."""
        value = abs(self.memory.read(fields["C"]))
        base = self.memory.read(fields["D"])
        self.memory.write(base + fields["B"], value)

    def step(self):
        """Выполняет одну команду по адресу pc."""
        first = self.memory.fetch(self.pc, 1)[0]
        size = command_size(first)
        if self.pc + size > self.code_size:
            raise MachineError(
                f"команда по адресу {self.pc} выходит за пределы программы"
            )
        command = decode(self.memory.fetch(self.pc, size))
        self.handlers[command.opcode](command.fields)
        self.pc += size

    def run(self):
        """Выполняет программу до конца загруженного кода."""
        while self.pc < self.code_size:
            self.step()


def run_program(data, memory_size=DEFAULT_MEMORY_SIZE):
    """Загружает машинный код в память, выполняет, возвращает память."""
    memory = Memory(memory_size)
    memory.load(data)
    Machine(memory, len(data)).run()
    return memory


def write_dump(path, rows):
    """Сохраняет дамп памяти в CSV-файл."""
    with open(path, "w", encoding=ENCODING, newline="") as dump_file:
        writer = csv.writer(dump_file, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)
