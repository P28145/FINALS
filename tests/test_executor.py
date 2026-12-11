import unittest

from executor import MachineExecutor
from machine_state import ExecutionStatus, MachineState
from parser import parse_program
from tape import Tape
from validator import validate_program


def make_executor(source, initial_input=""):
    program = parse_program(source)
    validate_program(program)
    state = MachineState(Tape(initial_input))
    return MachineExecutor(program, state), state


class ExecutorTests(unittest.TestCase):
    def test_each_instruction_counts_as_one_step(self):
        executor, state = make_executor("RIGHT\nWRITE x\nLEFT\nHALT\n")
        for expected_steps in range(1, 5):
            executor.step()
            self.assertEqual(state.steps, expected_steps)
        self.assertEqual(state.status, ExecutionStatus.HALTED)
        self.assertEqual(state.head_position, 0)
        self.assertEqual(state.tape.read(1), "x")
        self.assertEqual(state.program_counter, 3)

    def test_if_and_goto_jump_to_labels(self):
        executor, state = make_executor(
            "IF _ GOTO blank\nWRITE x\nblank: WRITE y\nHALT\n"
        )
        executor.step()
        self.assertEqual(state.program_counter, 2)
        executor.step()
        self.assertEqual(state.tape.read(), "y")

    def test_left_boundary_and_right_move(self):
        executor, state = make_executor("LEFT\nRIGHT\nHALT\n")
        executor.step()
        self.assertEqual(state.head_position, 0)
        executor.step()
        self.assertEqual(state.head_position, 1)

    def test_halt_keeps_pc_on_halt_and_blocks_future_steps(self):
        executor, state = make_executor("HALT\nRIGHT\n")
        executor.step()
        self.assertEqual(state.program_counter, 0)
        self.assertEqual(state.steps, 1)
        executor.step()
        self.assertEqual(state.steps, 1)
        self.assertEqual(state.status, ExecutionStatus.HALTED)

    def test_falling_past_final_instruction_is_error_after_counting_it(self):
        executor, state = make_executor("RIGHT\n")
        executor.step()
        self.assertEqual(state.status, ExecutionStatus.ERROR)
        self.assertEqual(state.steps, 1)
        self.assertEqual(state.head_position, 1)
        self.assertIn("fell past", state.message)

    def test_validation_failure_prevents_execution(self):
        with self.assertRaises(ValueError):
            validate_program(parse_program("UNKNOWN\n"))


if __name__ == "__main__":
    unittest.main()
