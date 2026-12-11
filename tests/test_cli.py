import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

from cli import main


class CliTests(unittest.TestCase):
    def test_run_displays_state_after_each_instruction(self):
        user_input = [
            "examples/append_one.txt",
            "",
            "RUN",
            "QUIT",
        ]
        output = io.StringIO()
        with patch("builtins.input", side_effect=user_input), patch(
            "cli.time.sleep"
        ) as sleep:
            with redirect_stdout(output):
                main()

        transcript = output.getvalue()
        self.assertEqual(transcript.count("Processing instruction:"), 4)
        self.assertIn("Tape: 1", transcript)
        self.assertIn("Status: HALTED", transcript)
        self.assertEqual(sleep.call_args_list, [call(0.8), call(0.8)])

    def test_empty_input_starts_with_a_single_blank_cell(self):
        with TemporaryDirectory() as directory:
            program_path = Path(directory) / "halt.txt"
            program_path.write_text("HALT\n", encoding="utf-8")
            user_input = [str(program_path), "", "QUIT"]
            output = io.StringIO()
            with patch("builtins.input", side_effect=user_input):
                with redirect_stdout(output):
                    main()

        tape_lines = [
            line for line in output.getvalue().splitlines()
            if line.startswith("Tape: ")
        ]
        self.assertEqual(tape_lines, ["Tape: _"])

    def test_set_command_runs_another_input_without_reloading_program(self):
        user_input = [
            "examples/append_one.txt",
            "101",
            "RUN",
            "SET 00",
            "RUN",
            "QUIT",
        ]
        output = io.StringIO()
        with patch("builtins.input", side_effect=user_input), patch(
            "cli.time.sleep"
        ):
            with redirect_stdout(output):
                main()

        transcript = output.getvalue()
        self.assertIn("Tape: 1011", transcript)
        self.assertIn("Tape: 001", transcript)
        self.assertEqual(transcript.count("Initial configuration:"), 1)


if __name__ == "__main__":
    unittest.main()
