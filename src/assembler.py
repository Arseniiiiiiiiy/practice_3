"""Ассемблер учебной виртуальной машины."""

import argparse
from pathlib import Path


SIZE = 10

LOAD, READ, WRITE, BSWAP = 50, 56, 21, 86

CODES = {
    "LOAD": LOAD,
    "READ": READ,
    "WRITE": WRITE,
    "BSWAP": BSWAP,
}

WIDTHS = {
    LOAD: (7, 24, 11),
    READ: (7, 24, 24),
    WRITE: (7, 24, 24),
    BSWAP: (7, 9, 24, 9, 24),
}


def parse_line(line):
    """Проверить операнды и вернуть кортеж полей."""
    name, *rest = line.split(maxsplit=1)

    if name.upper() not in CODES:
        raise ValueError(f"неизвестная команда {name}")

    code = CODES[name.upper()]
    widths = WIDTHS[code][1:]
    args = rest[0].split(",") if rest else []

    if len(args) != len(widths):
        raise ValueError(f"ожидается аргументов: {len(widths)}")

    fields = [code]

    for arg, width in zip(args, widths):
        if not arg.strip().isdecimal():
            raise ValueError(f"ожидается целое число: {arg}")

        value = int(arg)

        if value.bit_length() > width:
            raise ValueError(f"{value} не помещается в {width} бит")

        fields.append(value)

    return tuple(fields)


def assemble(text):
    """Разобрать программу и указать номер ошибочной строки."""
    program = []

    for number, line in enumerate(text.splitlines(), start=1):
        line = line.partition(";")[0].strip()

        if line:
            try:
                program.append(parse_line(line))
            except ValueError as error:
                raise ValueError(f"Строка {number}: {error}") from error

    return program


def encode(fields):
    """Упаковать поля от младших битов к старшим."""
    word = 0
    shift = 0

    for value, width in zip(fields, WIDTHS[fields[0]]):
        word |= value << shift
        shift += width

    return word.to_bytes(SIZE, "little")


def show_bytes(block):
    """Записать байты команды в шестнадцатеричном виде."""
    return ", ".join(f"0x{byte:02X}" for byte in block)


def main():
    """Прочитать исходный файл и обработать параметры запуска."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")

    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("-t", "--test", action="store_true")

    args = parser.parse_args()

    try:
        text = args.input.read_text(encoding="utf-8-sig")
        program = assemble(text)

        if args.input.resolve() == args.output.resolve():
            raise ValueError("Укажите другой выходной файл")

        blocks = [encode(fields) for fields in program]

        args.output.write_bytes(b"".join(blocks))

        print(f"Число команд: {len(blocks)}")

        if args.test:
            for block in blocks:
                print(show_bytes(block))

    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()