import unittest

from parser import parse_program


class ParserTests(unittest.TestCase):
    def test_preserves_lines_and_maps_forward_labels(self):
        program = parse_program("\nscan: IF _ GOTO done\nRIGHT\ndone: HALT\n")
        self.assertEqual([i.line_number for i in program.instructions], [2, 3, 4])
        self.assertEqual(program.labels["scan"], 0)
        self.assertEqual(program.labels["done"], 2)
        self.assertEqual(program.instructions[0].arguments, ("_", "GOTO", "done"))

    def test_label_only_line_is_preserved_for_validation(self):
        program = parse_program("orphan:\n")
        self.assertEqual(program.instructions[0].opcode, "")
        self.assertEqual(program.instructions[0].label, "orphan")

    def test_blank_lines_are_ignored(self):
        program = parse_program("\n  \t\nRIGHT\n")
        self.assertEqual(len(program.instructions), 1)
        self.assertEqual(program.instructions[0].line_number, 3)


if __name__ == "__main__":
    unittest.main()
