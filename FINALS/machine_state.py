"""Runtime state for a Turing machine execution."""

from dataclasses import dataclass
from enum import Enum

from tape import Tape


class ExecutionStatus(str, Enum):
    RUNNING = "RUNNING"
    HALTED = "HALTED"
    ERROR = "ERROR"
    LIMIT_REACHED = "LIsMIT REACHED"


@dataclass
class MachineState:
    tape: Tape
    program_counter: int = 0
    steps: int = 0
    status: ExecutionStatus = ExecutionStatus.RUNNING
    message: str = "Ready."
    last_instruction: str | None = None

    @property
    def head_position(self) -> int:
        """Expose the tape head as part of the machine's runtime state."""
        return self.tape.head_position
