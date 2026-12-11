"""Interactive command-line interface for the simulator."""

from pathlib import Path
import time

from controller import DEFAULT_STEP_LIMIT, SimulatorController
from machine_state import ExecutionStatus
from parser import parse_program
from validator import ProgramValidationError, validate_program


COMMANDS = "STEP, RUN, SHOW, SET, RESET, HELP, QUIT"
RUN_STEP_DELAY_SECONDS = 0.8


def main() -> None:
    print("Command-Based Turing Tape Simulator")
    while True:
        filename = input("Program filename: ").strip()
        if filename:
            try:
                source = Path(filename).read_text(encoding="utf-8")
                program = parse_program(source)
                validate_program(program)
                break
            except (OSError, UnicodeError) as error:
                print(f"Could not read program file: {error}")
            except ProgramValidationError as error:
                print(f"Program validation failed:\n{error}")
        else:
            print("Please enter a filename.")

    while True:
        initial_input = input("Initial tape input (use _ for blank): ")
        if any(symbol.isspace() for symbol in initial_input):
            print("Tape input cannot contain whitespace.")
            continue
        break

    try:
        controller = SimulatorController(
            program, initial_input, DEFAULT_STEP_LIMIT
        )
    except ValueError as error:
        print(f"Invalid initial configuration: {error}")
        return

    print("\nInitial configuration:")
    print(controller.format_state())

    while True:
        try:
            entered_command = input("\nCommand (HELP for options): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting simulator.")
            return

        parts = entered_command.split(maxsplit=1)
        command = parts[0].upper() if parts else ""
        argument = parts[1] if len(parts) == 2 else None

        if command == "STEP":
            if argument is not None:
                print("STEP does not take arguments.")
                continue
            controller.step()
            print(controller.format_state())
        elif command == "RUN":
            if argument is not None:
                print("RUN does not take arguments.")
                continue
            if controller.state.status is ExecutionStatus.RUNNING:
                while controller.state.status is ExecutionStatus.RUNNING:
                    controller.step()
                    print(f"\n{controller.format_state()}")
                    if controller.state.status is ExecutionStatus.RUNNING:
                        time.sleep(RUN_STEP_DELAY_SECONDS)
            else:
                print(controller.format_state())
        elif command == "SHOW":
            if argument is not None:
                print("SHOW does not take arguments.")
                continue
            print(controller.format_state())
        elif command == "RESET":
            if argument is not None:
                print("RESET does not take arguments.")
                continue
            controller.reset()
            print(controller.format_state())
        elif command == "SET":
            if argument is None:
                try:
                    new_input = input("New tape input (use _ for blank): ")
                except (EOFError, KeyboardInterrupt):
                    print("\nTape unchanged.")
                    continue
            else:
                new_input = argument

            if any(symbol.isspace() for symbol in new_input):
                print("Tape input cannot contain whitespace; tape unchanged.")
                continue
            try:
                controller.set_input(new_input)
            except ValueError as error:
                print(f"Invalid tape input: {error}")
                continue
            print(controller.format_state())
        elif command == "HELP":
            if argument is not None:
                print("HELP does not take arguments.")
                continue
            print(f"Available commands: {COMMANDS}")
        elif command == "QUIT":
            if argument is not None:
                print("QUIT does not take arguments.")
                continue
            print("Exiting simulator.")
            return
        elif command == "":
            continue
        else:
            print(
                f"Unknown command {entered_command!r}. "
                f"Available commands: {COMMANDS}"
            )
