"""Whole-program syntax and control-flow validation."""

import re

from parser import Program


LABEL_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
VALID_OPCODES = {"LEFT", "RIGHT", "WRITE", "IF", "GOTO", "HALT"}


class ProgramValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("\n".join(errors))


def validate_program(program: Program) -> None:
    """Raise with all detected errors instead of allowing partial execution."""
    errors: list[str] = []
    seen_labels: set[str] = set()
    jump_targets: list[tuple[int, str]] = []

    if not program.instructions:
        errors.append("Program is empty.")

    for instruction in program.instructions:
        line = instruction.line_number
        label = instruction.label
        if label is not None:
            if not LABEL_PATTERN.fullmatch(label):
                errors.append(f"Line {line}: malformed label {label!r}.")
            if label in seen_labels:
                errors.append(f"Line {line}: duplicate label {label!r}.")
            seen_labels.add(label)

        opcode = instruction.opcode
        arguments = instruction.arguments
        if not opcode:
            errors.append(f"Line {line}: label must be followed by an instruction.")
            continue
        if opcode not in VALID_OPCODES:
            errors.append(f"Line {line}: unknown instruction {opcode!r}.")
            continue

        if opcode in {"LEFT", "RIGHT", "HALT"}:
            if arguments:
                errors.append(f"Line {line}: {opcode} takes no arguments.")
        elif opcode == "WRITE":
            if len(arguments) != 1:
                errors.append(f"Line {line}: WRITE requires exactly one symbol.")
            elif not _valid_symbol(arguments[0]):
                errors.append(f"Line {line}: invalid WRITE symbol {arguments[0]!r}.")
        elif opcode == "GOTO":
            if len(arguments) != 1:
                errors.append(f"Line {line}: GOTO requires exactly one label.")
            else:
                jump_targets.append((line, arguments[0]))
        elif opcode == "IF":
            if (
                len(arguments) != 3
                or arguments[1] != "GOTO"
                or not _valid_symbol(arguments[0])
            ):
                errors.append(
                    f"Line {line}: expected 'IF symbol GOTO label'."
                )
            else:
                jump_targets.append((line, arguments[2]))

    for line, target in jump_targets:
        if target not in program.labels or not LABEL_PATTERN.fullmatch(target):
            errors.append(f"Line {line}: undefined or malformed jump target {target!r}.")

    if errors:
        raise ProgramValidationError(errors)


def _valid_symbol(symbol: str) -> bool:
    return len(symbol) == 1 and not symbol.isspace()
