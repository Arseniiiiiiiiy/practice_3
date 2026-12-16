"""Тесты интерпретатора УВМ."""

import unittest
from pathlib import Path

from src.assembler import assemble, encode
from src.vm import LIMIT, decode, dump, run


class MachineTests(unittest.TestCase):
    """Проверить память и декодирование."""

    def test_round_trip(self):
        """Проверить максимальные значения полей."""
        commands = [
            (50, 16777215, 2047),
            (56, 16777215, 16777215),
            (21, 16777215, 16777215),
            (86, 511, 16777215, 511, 16777215),
        ]

        for fields in commands:
            self.assertEqual(decode(encode(fields)), fields)

    def test_copy(self):
        """Сравнить копию и исходный массив с ожидаемыми числами."""
        path = Path(__file__).with_name("copy.asm")

        commands = assemble(path.read_text(encoding="utf-8"))

        memory = run(b"".join(encode(row) for row in commands))

        self.assertEqual(dump(memory, 100, 102), {100: 17, 101: 42, 102: 99})
        self.assertEqual(dump(memory, 200, 202), {200: 17, 201: 42, 202: 99})

    def test_zero(self):
        """Прочитать ноль из незаполненной ячейки."""
        program = encode((50, 4, 10)) + encode((56, 4, 5))

        self.assertEqual(run(program)[5], 0)
        self.assertEqual(dump({}, 7, 7), {7: 0})

    def test_invalid_range(self):
        """Отклонить неверные границы дампа."""
        for start, end in [(-1, 0), (3, 2), (0, LIMIT)]:
            with self.assertRaises(ValueError):
                dump({}, start, end)

    def test_invalid_code(self):
        """Распознать поврежденный код и неподдерживаемую операцию."""
        cases = [
            b"\x32",
            bytes(10),
            b"\x32" + b"\xff" * 9,
            encode((86, 0, 0, 0, 0)),
        ]

        for block in cases:
            with self.assertRaises(ValueError):
                run(block)