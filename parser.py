"""Parse source text into source-mapped machine instructions."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True)
class Instruction:
    opcode: str
    arguments: tuple[str, ...]
    line_number: int
    label: str | None = None

    def source_text(self) -> str:
        parts = ([f"{self.label}:"] if self.label is not None else [])
        parts.extend((self.opcode, *self.arguments))
        return " ".join(parts)


@dataclass(frozen=True)
class Program:
    instructions: tuple[Instruction, ...]
    labels: Mapping[str, int]


def parse_program(source: str) -> Program:
    """Parse nonblank lines while retaining their original line numbers."""
    instructions: list[Instruction] = []
    labels: dict[str, int] = {}

    for line_number, source_line in enumerate(source.splitlines(), start=1):
        tokens = source_line.strip().split()
        if not tokens:
            continue

        label: str | None = None
        first = tokens[0]
        if ":" in first:
            label, remainder = first.split(":", 1)
            if remainder:
                tokens[0] = remainder
            else:
                tokens = tokens[1:]

        if tokens:
            opcode, *arguments = tokens
        else:
            opcode, arguments = "", []

        instruction_index = len(instructions)
        instructions.append(
            Instruction(opcode, tuple(arguments), line_number, label)
        )
        if label is not None:
            labels.setdefault(label, instruction_index)

    return Program(tuple(instructions), MappingProxyType(labels))
