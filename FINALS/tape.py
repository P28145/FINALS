"""Sparse, one-way tape used by the Turing machine."""


class Tape:
    """An unbounded tape that stores only nonblank cells."""

    BLANK = "_"

    def __init__(self, initial_input: str = "") -> None:
        self._cells: dict[int, str] = {}
        self.head_position = 0
        self._display_end = max(0, len(initial_input) - 1)
        for position, symbol in enumerate(initial_input):
            self._validate_symbol(symbol)
            if symbol != self.BLANK:
                self._cells[position] = symbol

    @staticmethod
    def _validate_position(position: int) -> None:
        if not isinstance(position, int) or isinstance(position, bool) or position < 0:
            raise ValueError("Tape positions must be nonnegative integers.")

    @staticmethod
    def _validate_symbol(symbol: str) -> None:
        if not isinstance(symbol, str) or len(symbol) != 1 or symbol.isspace():
            raise ValueError("A tape symbol must be exactly one non-whitespace character.")

    def read(self, position: int | None = None) -> str:
        """Read a cell, defaulting to the current head position."""
        actual_position = self.head_position if position is None else position
        self._validate_position(actual_position)
        return self._cells.get(actual_position, self.BLANK)

    def write(self, symbol: str, position: int | None = None) -> None:
        """Write a symbol at the head, or at an explicitly supplied position."""
        actual_position = self.head_position if position is None else position
        self._validate_position(actual_position)
        self._validate_symbol(symbol)
        self._display_end = max(self._display_end, actual_position)
        if symbol == self.BLANK:
            self._cells.pop(actual_position, None)
        else:
            self._cells[actual_position] = symbol

    def move_left(self) -> None:
        """Move left unless already at the leftmost position."""
        self.head_position = max(0, self.head_position - 1)

    def move_right(self) -> None:
        """Move one cell to the right."""
        self.head_position += 1
        self._display_end = max(self._display_end, self.head_position)

    @property
    def display_end(self) -> int:
        """Return the furthest position needed to show the tape so far."""
        return self._display_end

    def nonblank_cells(self) -> dict[int, str]:
        """Return a copy of every nonblank cell, keyed by tape position."""
        return dict(self._cells)
