# Command-Based Turing Tape Simulator

A small Python command-line program for experimenting with a deterministic
Turing machine. It uses an unbounded, one-way tape, a program counter, and a
small instruction language suitable for Automata Theory exercises.


## Requirements

- Python 3.10 or newer (the code uses built-in generic type annotations).
- No third-party packages.

## Project structure

```text
turing-tape-simulator/
├── main.py
├── tape.py
├── machine_state.py
├── parser.py
├── validator.py
├── executor.py
├── controller.py
├── cli.py
├── tests/
└── examples/
```

- `tape.py` stores nonblank cells sparsely and implements tape reads, writes,
  and head movement.
- `machine_state.py` holds the tape, program counter, executed-step count,
  status, and status details.
- `parser.py` converts source lines into instructions and maps labels to
  instruction indexes while retaining source line numbers.
- `validator.py` checks the complete program before execution starts.
- `executor.py` executes at most one instruction per call.
- `controller.py` coordinates the executor, step limit, reset, and read-only
  state display.
- `cli.py` handles interactive input and commands.
- `main.py` is the terminal entry point.
- `examples/append_one.txt` demonstrates appending `1` to a binary string.


## Run the simulator

From this directory, run:

```sh
python main.py
```

Enter a program filename, such as `examples/append_one.txt`, then the initial
tape input. Use `_` in the input to leave a blank between supplied symbols.
Press Enter at the initial-input prompt to start with a blank tape. The CLI
uses the default execution limit of `10000` automatically.

The display shows a continuous tape strip, including blank cells in between,
and marks the current head with a caret on the line below. For example, an input
of six zeroes displays `Tape: 000000`; the caret shows which symbol is currently
under the head. With empty input, the tape starts as a single displayed blank
cell. The visible strip grows only to include the input and positions reached
or changed during execution, so it avoids displaying unused zeroes. The display
shows the current instruction, execution status, and number of instructions
executed. `RUN` displays the tape and machine state after every executed
instruction, so every change is visible. `SHOW` only reads and displays state;
it does not advance the machine.

## Instruction syntax

Each nonblank line contains one instruction. Commands are uppercase and
case-sensitive. Spaces or tabs separate tokens.

| Instruction | Effect |
| --- | --- |
| `LEFT` | Move left, stopping at position 0. |
| `RIGHT` | Move right one cell. |
| `WRITE s` | Write one symbol at the head; `_` erases the cell. |
| `IF s GOTO label` | Jump to `label` if the current cell contains `s`. |
| `GOTO label` | Jump unconditionally to `label`. |
| `HALT` | Stop successfully, leaving the PC on this instruction. |

`_` denotes a blank cell, both when matching in `IF _ GOTO label` and when
erasing with `WRITE _`. Any other symbol is one non-whitespace character.
Labels use the form `name:` before an instruction, for example:

```text
scan: IF _ GOTO done
RIGHT
GOTO scan
done: HALT
```

Labels must match `[A-Za-z][A-Za-z0-9_]*`, be unique, and name an existing
instruction. Forward references are allowed. A label-only line is invalid.
Blank lines and leading/trailing whitespace are ignored. Comments are not
supported and are rejected like other unknown syntax.

## Step counting, limits, and errors

Every executed instruction counts once, including `IF`, `GOTO`, and `HALT`.
Labels and blank source lines do not count. The step count is cumulative until
`RESET`. If execution remains active after the configured number of steps, the
status becomes `LIMIT REACHED`. Reaching this limit does not prove the program
will never halt. A `HALT` or runtime error on the final permitted step takes
precedence and is reported instead.

The complete program is validated before execution. Validation messages name
the source line and reason. File errors, invalid tape input, and invalid step
limits are reported rather than silently ignored. Falling beyond the final
instruction without executing `HALT` is a runtime error.

## Interactive commands

- `STEP` executes one instruction and displays the updated state.
- `RUN` executes until halted, errored, or limited, displaying the state after
  each instruction with a 0.8-second pause between active steps.
- `SHOW` displays state without executing.
- `SET` replaces the tape input and restarts the loaded program. You can enter
  the new input after `SET` when prompted, or provide it directly, for example
  `SET 0110`. This lets you try another input without loading the program file
  again. The machine must still be run on the new input with `RUN` or `STEP`.
- `RESET` restores the original input tape, head at 0, first instruction,
  zero steps, and `RUNNING` status. The loaded program remains unchanged.
- `HELP` lists the available commands.
- `QUIT` exits.

After `HALTED`, `ERROR`, or `LIMIT REACHED`, execution remains stopped until
`RESET`.

## Tests

Run the tests with Python's built-in test runner:

```sh
python -m unittest discover -s tests -v
```

