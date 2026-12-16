"""Кодирование и декодирование команд УВМ."""

from .errors import AssemblerError, MachineError
from .isa import BYTE_ORDER, OPCODE_MASK, SPECS_BY_OPCODE, Command, field_bounds


def spec_for_opcode(opcode):
    """Возвращает формат команды по коду операции."""
    spec = SPECS_BY_OPCODE.get(opcode)
    if spec is None:
        raise MachineError(f"неизвестный код операции: {opcode}")
    return spec


def command_size(first_byte):
    """Определяет размер команды в байтах по её первому байту."""
    return spec_for_opcode(first_byte & OPCODE_MASK).size


def validate(command):
    """Проверяет, что значения полей помещаются в отведённые биты."""
    spec = spec_for_opcode(command.opcode)
    for field in spec.fields:
        value = command.fields[field.letter]
        low, high = field_bounds(field)
        if not low <= value <= high:
            raise AssemblerError(
                f"поле {field.letter} ({field.key}) = {value} "
                f"вне диапазона {low}..{high}"
            )


def encode(command):
    """Переводит команду из внутреннего представления в байты."""
    validate(command)
    spec = spec_for_opcode(command.opcode)
    word = command.opcode
    for field in spec.fields:
        mask = (1 << field.width) - 1
        word |= (command.fields[field.letter] & mask) << field.shift
    return word.to_bytes(spec.size, BYTE_ORDER)


def sign_extend(raw, width):
    """Превращает беззнаковое значение поля в знаковое (доп. код)."""
    sign_bit = 1 << (width - 1)
    if raw & sign_bit:
        return raw - (1 << width)
    return raw


def extract_field(word, field):
    """Достаёт значение одного поля из целого слова команды."""
    raw = (word >> field.shift) & ((1 << field.width) - 1)
    if field.signed:
        return sign_extend(raw, field.width)
    return raw


def decode(data):
    """Переводит байты команды во внутреннее представление."""
    if not data:
        raise MachineError("пустой фрагмент вместо команды")
    spec = spec_for_opcode(data[0] & OPCODE_MASK)
    if len(data) < spec.size:
        raise MachineError(
            f"команда {spec.name} обрезана: нужно {spec.size} байт"
        )
    word = int.from_bytes(data[:spec.size], BYTE_ORDER)
    fields = {f.letter: extract_field(word, f) for f in spec.fields}
    return Command(spec.opcode, fields)
