"""Execute one validated instruction at a time."""

from machine_state import ExecutionStatus, MachineState
from parser import Program


class MachineExecutor:
    def __init__(self, program: Program, state: MachineState) -> None:
        self.program = program
        self.state = state

    def step(self) -> MachineState:
        """Execute at most one instruction and return the updated state."""
        state = self.state
        if state.status is not ExecutionStatus.RUNNING:
            return state

        pc = state.program_counter
        if pc < 0 or pc >= len(self.program.instructions):
            state.status = ExecutionStatus.ERROR
            state.message = "Program counter is outside the program."
            return state

        instruction = self.program.instructions[pc]
        opcode = instruction.opcode
        arguments = instruction.arguments
        state.last_instruction = instruction.source_text()
        state.steps += 1

        if opcode == "LEFT":
            state.tape.move_left()
            state.program_counter += 1
        elif opcode == "RIGHT":
            state.tape.move_right()
            state.program_counter += 1
        elif opcode == "WRITE":
            state.tape.write(arguments[0])
            state.program_counter += 1
        elif opcode == "IF":
            symbol, _, target = arguments
            if state.tape.read() == symbol:
                state.program_counter = self.program.labels[target]
            else:
                state.program_counter += 1
        elif opcode == "GOTO":
            state.program_counter = self.program.labels[arguments[0]]
        elif opcode == "HALT":
            state.status = ExecutionStatus.HALTED
            state.message = "Machine halted successfully."

        if (
            state.status is ExecutionStatus.RUNNING
            and state.program_counter >= len(self.program.instructions)
        ):
            state.status = ExecutionStatus.ERROR
            state.message = "Execution fell past the final instruction without HALT."
        return state
