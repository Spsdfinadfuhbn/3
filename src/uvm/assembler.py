"""Ассемблер: YAML-текст -> внутреннее представление -> машинный код."""

import yaml

from .codec import encode, validate
from .errors import AssemblerError
from .isa import SPECS_BY_NAME, Command

SINGLE_KEY = 1


def is_integer(value):
    """Проверяет, что значение - целое число (bool не считается)."""
    return isinstance(value, int) and not isinstance(value, bool)


def load_yaml(text):
    """Разбирает YAML и проверяет, что программа - список команд."""
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise AssemblerError(f"ошибка YAML: {error}") from error
    if data is None:
        return []
    if not isinstance(data, list):
        raise AssemblerError("программа должна быть списком команд")
    return data


def check_fields(spec, args):
    """Проверяет, что заданы ровно те поля, что нужны команде."""
    if not isinstance(args, dict):
        raise AssemblerError(f"{spec.name}: ожидается словарь полей")
    expected = {field.key for field in spec.fields}
    missing = sorted(expected - set(args))
    extra = sorted(set(args) - expected)
    if missing or extra:
        raise AssemblerError(
            f"{spec.name}: не хватает полей {missing}, лишние поля {extra}"
        )
    for key, value in args.items():
        if not is_integer(value):
            raise AssemblerError(f"{spec.name}: поле {key} не целое число")


def build_command(item):
    """Строит команду из одного элемента списка YAML."""
    if not isinstance(item, dict) or len(item) != SINGLE_KEY:
        raise AssemblerError("элемент должен быть вида {команда: поля}")
    name, args = next(iter(item.items()))
    spec = SPECS_BY_NAME.get(name)
    if spec is None:
        raise AssemblerError(f"неизвестная команда: {name}")
    check_fields(spec, args)
    fields = {field.letter: args[field.key] for field in spec.fields}
    command = Command(spec.opcode, fields)
    validate(command)
    return command


def parse_program(text):
    """Переводит текст программы во внутреннее представление."""
    commands = []
    for index, item in enumerate(load_yaml(text), start=1):
        try:
            commands.append(build_command(item))
        except AssemblerError as error:
            raise AssemblerError(f"команда №{index}: {error}") from error
    return commands


def assemble(commands):
    """Переводит внутреннее представление в машинный код."""
    return b"".join(encode(command) for command in commands)


def format_fields(command):
    """Форматирует команду как поля и значения: A=4, B=47, C=373."""
    parts = [f"A={command.opcode}"]
    parts.extend(f"{k}={v}" for k, v in command.fields.items())
    return ", ".join(parts)


def format_bytes(data):
    """Форматирует байты как в спецификации: 0xE4, 0x05, ..."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
