import unittest

from tape import Tape


class TapeTests(unittest.TestCase):
    def test_empty_tape_and_unvisited_cells_are_blank(self):
        tape = Tape()
        self.assertEqual(tape.head_position, 0)
        self.assertEqual(tape.read(), "_")
        self.assertEqual(tape.read(100), "_")
        self.assertEqual(tape.nonblank_cells(), {})

    def test_write_replace_and_erase(self):
        tape = Tape("101")
        tape.write("x", 1)
        self.assertEqual(tape.read(1), "x")
        tape.write("_", 1)
        self.assertEqual(tape.read(1), "_")
        self.assertEqual(tape.nonblank_cells(), {0: "1", 2: "1"})

    def test_moves_and_left_boundary(self):
        tape = Tape()
        tape.move_left()
        self.assertEqual(tape.head_position, 0)
        tape.move_right()
        self.assertEqual(tape.head_position, 1)

    def test_initial_underscores_are_blank_and_input_must_not_have_whitespace(self):
        tape = Tape("1_0")
        self.assertEqual(tape.nonblank_cells(), {0: "1", 2: "0"})
        with self.assertRaises(ValueError):
            Tape("1 0")

    def test_arbitrary_positions_are_validated(self):
        tape = Tape()
        with self.assertRaises(ValueError):
            tape.read(-1)
        with self.assertRaises(ValueError):
            tape.write("x", -1)
        with self.assertRaises(ValueError):
            tape.write(" ")


if __name__ == "__main__":
    unittest.main()
