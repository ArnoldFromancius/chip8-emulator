# CHIP-8 Emulator

A CHIP-8 emulator implemented in Python from scratch, with Pygame providing graphics rendering, keyboard input and audio output.

This project was developed to explore processor architecture, instruction execution, memory management, binary operations and object-oriented programming.

## Gameplay

![CHIP-8 gameplay](docs/gameplay.gif)

## Features

- 34 implemented CHIP-8 instructions
- 4 KB of memory
- 16 general-purpose 8-bit registers
- 16-level subroutine stack
- 64 × 32 monochrome display
- Sprite rendering and collision detection
- 16-key hexadecimal keypad
- Delay and sound timers operating at 60 Hz
- Configurable CPU frequency
- Command-line ROM loading
- Automated CPU unit tests using pytest

## Requirements

- Python 3
- Pygame

## Installation

Clone the repository:

```bash
git clone https://github.com/ArnoldFromancius/chip8-emulator.git
cd chip8-emulator
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py path/to/game.ch8
```

Press ESC to exit the emulator.

## Keyboard Mapping

The original CHIP-8 hexadecimal keypad is mapped to a standard keyboard:

```text
CHIP-8 Keypad       Keyboard

 1  2  3  C         1  2  3  4
 4  5  6  D         Q  W  E  R
 7  8  9  E         A  S  D  F
 A  0  B  F         Z  X  C  V
```

## Project Structure

```text
chip8-emulator/
├── main.py
├── src/
│   ├── cpu.py
│   ├── constants.py
│   └── frontend.py
├── tests/
│   └── test_cpu.py
├── docs/
│   └── gameplay.gif
├── requirements.txt
└── README.md
```

The CPU implementation is separated from the graphical frontend, allowing instruction execution and machine state to be tested independently.

## Testing and Validation

The emulator was validated using automated unit tests, diagnostic ROMs and actual gameplay.

| Test | Result |
|---|---|
| IBM Logo | Passed |
| Corax+ Opcode Test | Passed |
| Flags Test | Passed |
| Quirks Test | Behaviour verified |
| Keypad Test | Passed |
| Beep Test | Passed |
| Pong | Playable |
| Space Invaders | Playable |

Run the automated tests with:

```bash
python -m pytest -q
```

Diagnostic ROMs are available from the [Timendus CHIP-8 Test Suite](https://github.com/Timendus/chip8-test-suite).

## Compatibility

The emulator implements a combination of CHIP-8 compatibility conventions:

- Shift instructions operate on VX.
- Register load and store instructions preserve the index register.
- Sprites are clipped at display boundaries.
- Logical instructions do not automatically reset VF.
- BNNN uses V0 as the jump offset.
- FX0A waits for a key press and release.
- Drawing instructions do not wait for vertical blanking.

SUPER-CHIP and XO-CHIP extensions are outside the scope of this implementation.

Third-party ROM binaries are not distributed with this repository.

## Technical Concepts

- Fetch-decode-execute cycle
- Opcode decoding and bitwise operations
- Register and memory manipulation
- Stack-based subroutine execution
- XOR-based sprite rendering
- Independent CPU, timer and rendering frequencies
- Object-oriented design
- Unit testing and instruction validation
