import unittest
from pathlib import Path

from controller import SimulatorController
from machine_state import ExecutionStatus
from parser import parse_program
from validator import validate_program


SAMPLE = """scan: IF _ GOTO append
RIGHT
GOTO scan
append: WRITE 1
HALT
"""


def make_controller(source, initial_input="", limit=10000):
    program = parse_program(source)
    validate_program(program)
    return SimulatorController(program, initial_input, limit)


class ControllerTests(unittest.TestCase):
    def test_append_one_to_101(self):
        controller = make_controller(SAMPLE, "101")
        state = controller.run()
        self.assertEqual(state.tape.nonblank_cells(), {0: "1", 1: "0", 2: "1", 3: "1"})
        self.assertEqual(state.head_position, 3)
        self.assertEqual(state.steps, 12)
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_append_one_to_empty_input(self):
        controller = make_controller(SAMPLE)
        state = controller.run()
        self.assertEqual(state.tape.nonblank_cells(), {0: "1"})
        self.assertEqual(state.head_position, 0)
        self.assertEqual(state.steps, 3)
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_append_one_to_four_zeroes(self):
        controller = make_controller(SAMPLE, "0000")
        state = controller.run()
        self.assertEqual(
            state.tape.nonblank_cells(),
            {0: "0", 1: "0", 2: "0", 3: "0", 4: "1"},
        )
        self.assertEqual(state.head_position, 4)
        self.assertEqual(state.steps, 15)
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_palindrome_example_accepts_0110_and_101(self):
        source = (
            Path(__file__).parent.parent / "examples" / "palindrom_one.txt"
        ).read_text(encoding="utf-8")
        for input_text in ("0110", "101"):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                output_position = max(state.tape.nonblank_cells())
                self.assertEqual(state.tape.read(output_position), "1")
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_palindrome_example_rejects_100(self):
        source = (
            Path(__file__).parent.parent / "examples" / "palindrom_one.txt"
        ).read_text(encoding="utf-8")
        controller = make_controller(source, "100")
        state = controller.run()
        output_position = max(state.tape.nonblank_cells())
        self.assertEqual(state.tape.read(output_position), "0")
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_add_one_example_handles_binary_carry(self):
        source = (
            Path(__file__).parent.parent / "examples" / "add_one.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_output in (
            ("1011", "1100"),
            ("111", "1000"),
            ("0", "1"),
            ("0011", "0100"),
            ("", "1"),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                tape_end = max(state.tape.display_end, len(expected_output) - 1)
                actual_output = "".join(
                    state.tape.read(position)
                    for position in range(tape_end + 1)
                ).rstrip("_")
                self.assertEqual(actual_output, expected_output)
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_run_train_zero_removes_trailing_zeroes(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "Run_Train_zero.txt"
        ).read_text(encoding="utf-8")
        controller = make_controller(source, "1101000")
        state = controller.run()

        self.assertEqual(state.tape.nonblank_cells(), {
            0: "1",
            1: "1",
            2: "0",
            3: "1",
        })
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_even_palindrome_example(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "even_palindrom.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_result in (
            ("0110", "1"),
            ("11", "1"),
            ("", "1"),
            ("101", "0"),
            ("10", "0"),
            ("010", "0"),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                output_position = max(state.tape.nonblank_cells())
                self.assertEqual(
                    state.tape.read(output_position), expected_result
                )
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_even_palindrome_short_example(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "even_pal.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_result in (
            ("101", "0"),
            ("1001", "1"),
            ("100", "0"),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                output_position = max(state.tape.nonblank_cells())
                self.assertEqual(
                    state.tape.read(output_position), expected_result
                )
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_odd_palindrome_example(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "odd_pal.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_result in (
            ("010", "1"),
            ("101", "1"),
            ("1001", "0"),
            ("100", "0"),
            ("10101", "1"),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                output_position = max(state.tape.nonblank_cells())
                self.assertEqual(
                    state.tape.read(output_position), expected_result
                )
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_decrement_one_example_uses_fixed_width_borrow(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "decrement_one.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_output in (
            ("1000", "0111"),
            ("10", "01"),
            ("1010", "1001"),
            ("0000", "1111"),
            ("1", "0"),
            ("", ""),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                actual_output = "".join(
                    state.tape.read(position)
                    for position in range(len(expected_output))
                )
                self.assertEqual(actual_output, expected_output)
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_multiply_two_example_multiplies_by_binary_eleven(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "multiply_two.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_output in (
            ("1011", "100001"),
            ("1", "11"),
            ("10", "110"),
            ("111", "10101"),
            ("0", "0"),
            ("", "0"),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                actual_output = "".join(
                    state.tape.read(position)
                    for position in range(len(expected_output))
                )
                self.assertEqual(actual_output, expected_output)
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_binary_10_division_shifts_right_and_drops_last_bit(self):
        source = (
            Path(__file__).parent.parent
            / "examples"
            / "binary_10.txt"
        ).read_text(encoding="utf-8")
        for input_text, expected_output in (
            ("101010", "010101"),
            ("110", "011"),
            ("1", "0"),
            ("0", "0"),
            ("", ""),
        ):
            with self.subTest(input_text=input_text):
                controller = make_controller(source, input_text)
                state = controller.run()
                actual_output = "".join(
                    state.tape.read(position)
                    for position in range(len(expected_output))
                )
                self.assertEqual(actual_output, expected_output)
                self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_step_limit_and_terminal_instruction_on_last_allowed_step(self):
        limited = make_controller("RIGHT\nGOTO loop\nloop: GOTO loop\n", limit=2)
        state = limited.run()
        self.assertEqual(state.steps, 2)
        self.assertEqual(state.status, ExecutionStatus.LIMIT_REACHED)
        limited.step()
        self.assertEqual(state.steps, 2)

        halts = make_controller("RIGHT\nHALT\n", limit=2)
        final = halts.run()
        self.assertEqual(final.steps, 2)
        self.assertEqual(final.status, ExecutionStatus.HALTED)

    def test_reset_restores_tape_position_pc_count_and_status(self):
        controller = make_controller("RIGHT\nWRITE x\nHALT\n", "a_", limit=3)
        controller.run()
        program_before = controller.program
        state = controller.reset()
        self.assertEqual(state.tape.nonblank_cells(), {0: "a"})
        self.assertEqual(state.head_position, 0)
        self.assertEqual(state.program_counter, 0)
        self.assertEqual(state.steps, 0)
        self.assertEqual(state.status, ExecutionStatus.RUNNING)
        self.assertIs(controller.program, program_before)

    def test_set_input_restarts_same_program_with_new_tape(self):
        controller = make_controller(SAMPLE, "101")
        loaded_program = controller.program
        first_run = controller.run()
        self.assertEqual(first_run.tape.nonblank_cells()[3], "1")

        state = controller.set_input("00")
        self.assertEqual(state.tape.nonblank_cells(), {0: "0", 1: "0"})
        self.assertEqual(state.program_counter, 0)
        self.assertEqual(state.steps, 0)
        self.assertEqual(state.status, ExecutionStatus.RUNNING)

        second_run = controller.run()
        self.assertEqual(second_run.tape.nonblank_cells(), {0: "0", 1: "0", 2: "1"})
        self.assertIs(controller.program, loaded_program)

    def test_show_is_read_only_and_lists_distant_nonblank_cells(self):
        controller = make_controller("HALT\n", "1")
        controller.state.tape.write("z", 100)
        before = (
            controller.state.program_counter,
            controller.state.steps,
            controller.state.status,
            controller.state.tape.nonblank_cells(),
        )
        display = controller.format_state()
        after = (
            controller.state.program_counter,
            controller.state.steps,
            controller.state.status,
            controller.state.tape.nonblank_cells(),
        )
        self.assertEqual(before, after)
        self.assertEqual(display.splitlines()[0], f"Tape: 1{'_' * 99}z")
        self.assertIn("^", display.splitlines()[1])
        self.assertIn("Steps executed: 0", display)
        self.assertIn("Processing instruction: HALT", display)

    def test_display_reports_steps_executed_including_halt(self):
        controller = make_controller("RIGHT\nHALT\n")
        controller.run()

        self.assertIn("Steps executed: 2", controller.format_state())

    def test_tape_is_displayed_as_a_contiguous_string_with_head_marker(self):
        controller = make_controller("RIGHT\n" * 6 + "HALT\n", "000000")
        self.assertEqual(controller.format_state().splitlines()[:2], [
            "Tape: 000000",
            "      ^",
        ])
        for _ in range(6):
            controller.step()
        lines = controller.format_state().splitlines()
        self.assertEqual(lines[0], "Tape: 000000_")
        self.assertEqual(lines[1], "            ^")

    def test_step_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            make_controller("HALT\n", limit=0)


if __name__ == "__main__":
    unittest.main()
