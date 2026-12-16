"""Интерпретатор учебной виртуальной машины."""

import argparse
import json
from pathlib import Path

from src.assembler import BSWAP, LOAD, READ, SIZE, WIDTHS, WRITE


CODE_BITS = 7
ADDRESS_BITS = 24
LIMIT = 1 << ADDRESS_BITS
FIRST = 0


def decode(block):
    """Извлечь поля из одной двоичной команды."""
    if len(block) != SIZE:
        raise ValueError("Неполная команда")

    word = int.from_bytes(block, "little")
    code = word & ((1 << CODE_BITS) - 1)

    if code not in WIDTHS:
        raise ValueError(f"Неизвестный код {code}")

    fields = []

    for width in WIDTHS[code]:
        fields.append(word & ((1 << width) - 1))
        word >>= width

    if word:
        raise ValueError("Ненулевые резервные биты")

    return tuple(fields)


def execute(fields, memory):
    """Выполнить загрузку, косвенное чтение или запись."""
    if fields[0] == BSWAP:
        raise ValueError("Этап 3 не поддерживает выполнение BSWAP")

    code, source, target = fields

    if code == LOAD:
        memory[source] = target

    elif code == READ:
        address = memory.get(source, 0)
        memory[target] = memory.get(address, 0)

    elif code == WRITE:
        address = memory.get(target, 0)
        memory[address] = memory.get(source, 0)


def run(program):
    """Последовательно выполнить команды в отдельной памяти данных."""
    memory = {}

    for offset in range(0, len(program), SIZE):
        block = program[offset:offset + SIZE]

        try:
            execute(decode(block), memory)

        except ValueError as error:
            number = offset // SIZE + 1
            raise ValueError(f"Команда {number}: {error}") from error

    return memory


def dump(memory, start, end):
    """Выбрать ячейки диапазона, включая обе границы."""
    if not FIRST <= start <= end < LIMIT:
        raise ValueError(f"Нужен диапазон от 0 до {LIMIT - 1}")

    return {i: memory.get(i, 0) for i in range(start, end + 1)}


def main():
    """Выполнить файл и сохранить выбранные ячейки в JSON."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")

    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)

    args = parser.parse_args()

    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Укажите другой выходной файл")

        memory = run(args.input.read_bytes())

        cells = dump(memory, args.start, args.end)

        text = json.dumps(cells, indent=2)

        args.output.write_text(text, encoding="utf-8")

    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()