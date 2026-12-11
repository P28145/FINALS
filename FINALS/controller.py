"""Coordinate machine execution, reset, step limits, and state display."""

from machine_state import ExecutionStatus, MachineState
from parser import Program
from tape import Tape
from executor import MachineExecutor


DEFAULT_STEP_LIMIT = 10000


class SimulatorController:
    def __init__(
        self,
        program: Program,
        initial_input: str = "",
        step_limit: int = DEFAULT_STEP_LIMIT,
    ) -> None:
        if not isinstance(step_limit, int) or isinstance(step_limit, bool) or step_limit <= 0:
            raise ValueError("Step limit must be a positive integer.")
        self.program = program
        self.initial_input = initial_input
        self.step_limit = step_limit
        self.reset()

    def reset(self) -> MachineState:
        """Restore initial tape and runtime counters without changing Program."""
        return self._start_with_tape(Tape(self.initial_input))

    def set_input(self, initial_input: str) -> MachineState:
        """Replace the initial tape input and restart the loaded program."""
        tape = Tape(initial_input)
        self.initial_input = initial_input
        return self._start_with_tape(tape)

    def _start_with_tape(self, tape: Tape) -> MachineState:
        self.state = MachineState(tape)
        self.executor = MachineExecutor(self.program, self.state)
        return self.state

    def step(self) -> MachineState:
        if self.state.status is ExecutionStatus.RUNNING:
            self.executor.step()
            self._apply_step_limit()
        return self.state

    def run(self) -> MachineState:
        while self.state.status is ExecutionStatus.RUNNING:
            if self.state.steps >= self.step_limit:
                self.state.status = ExecutionStatus.LIMIT_REACHED
                self.state.message = (
                    f"Step limit of {self.step_limit} reached; "
                    "this does not prove the program will never halt."
                )
                break
            self.executor.step()
            self._apply_step_limit()
        return self.state

    def _apply_step_limit(self) -> None:
        if (
            self.state.status is ExecutionStatus.RUNNING
            and self.state.steps >= self.step_limit
        ):
            self.state.status = ExecutionStatus.LIMIT_REACHED
            self.state.message = (
                f"Step limit of {self.step_limit} reached; "
                "this does not prove the program will never halt."
            )

    def format_state(self) -> str:
        """Format the visible tape strip and runtime state without mutation."""
        state = self.state
        tape = state.tape
        cells = tape.nonblank_cells()
        symbols = "".join(
            cells.get(position, Tape.BLANK)
            for position in range(tape.display_end + 1)
        )
        head_marker = " " * (len("Tape: ") + state.head_position) + "^"

        pc = state.program_counter
        if 0 <= pc < len(self.program.instructions):
            current = self.program.instructions[pc].source_text()
        elif state.last_instruction is not None:
            current = f"last: {state.last_instruction}"
        else:
            current = "(none)"

        lines = [
            f"Tape: {symbols}",
            head_marker,
            f"Head index: {state.head_position}",
            f"Program counter: {pc}",
            f"Steps executed: {state.steps}",
            f"Processing instruction: {current}",
            f"Status: {state.status.value}",
            f"Message: {state.message}",
        ]
        return "\n".join(lines)
