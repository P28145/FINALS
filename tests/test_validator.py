import unittest

from parser import parse_program
from validator import ProgramValidationError, validate_program


class ValidatorTests(unittest.TestCase):
    def assert_invalid(self, source, expected):
        with self.assertRaises(ProgramValidationError) as context:
            validate_program(parse_program(source))
        self.assertIn(expected, str(context.exception))

    def test_valid_forward_jumps_and_labels(self):
        validate_program(parse_program("GOTO finish\nstart: RIGHT\nfinish: HALT\n"))

    def test_empty_program(self):
        self.assert_invalid("\n", "Program is empty")

    def test_duplicate_and_malformed_labels(self):
        self.assert_invalid("bad-name: RIGHT\n", "malformed label")
        self.assert_invalid("same: RIGHT\nsame: HALT\n", "duplicate label")

    def test_undefined_target_and_wrong_argument_count(self):
        self.assert_invalid("GOTO missing\n", "undefined")
        self.assert_invalid("RIGHT extra\n", "takes no arguments")
        self.assert_invalid("WRITE\n", "exactly one symbol")

    def test_unknown_instruction_and_invalid_symbols(self):
        self.assert_invalid("JUMP there\nthere: HALT\n", "unknown instruction")
        self.assert_invalid("WRITE _x\n", "invalid WRITE symbol")

    def test_if_requires_exact_syntax(self):
        self.assert_invalid("IF _ GO somewhere\nsomewhere: HALT\n", "expected 'IF symbol GOTO label'")
        self.assert_invalid("IF _ GOTO missing\n", "undefined")

    def test_comments_are_rejected_as_unknown_syntax(self):
        self.assert_invalid("# comment\n", "unknown instruction")


if __name__ == "__main__":
    unittest.main()
