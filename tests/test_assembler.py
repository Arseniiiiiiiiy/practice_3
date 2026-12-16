"""Проверки полей команд УВМ."""

import unittest
from pathlib import Path

from src.assembler import assemble, show_fields


SPEC = Path(__file__).with_name("spec.asm")


class AssemblerTests(unittest.TestCase):
    """Проверить команды и диагностику ассемблера."""

    def test_fields(self):
        """Сравнить поля с примерами варианта 4."""
        program = assemble(SPEC.read_text(encoding="utf-8"))
        self.assertEqual(program, [
            (50, 552, 213),
            (56, 425, 684),
            (21, 234, 855),
            (86, 167, 400, 9, 767),
        ])
        self.assertEqual(show_fields(program[0]), "A=50, B=552, C=213")

    def test_comments(self):
        """Пропустить пустые строки и комментарии."""
        self.assertEqual(assemble("; x\n\nload 1, 0 ; y"), [(50, 1, 0)])

    def test_errors(self):
        """Проверить синтаксис и выход за границы полей."""
        cases = [
            "ADD 1, 2", "READ 1", "LOAD 1 2", "WRITE -1, 2",
            "LOAD 0, 2048", "READ 16777216, 1", "WRITE 1, 16777216",
            "BSWAP 512, 0, 0, 0", "BSWAP 1, 0, 512, 0",
        ]
        for line in cases:
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "Строка 2"):
                    assemble("\n" + line)
