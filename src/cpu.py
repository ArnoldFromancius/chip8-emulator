import random

from src.constants import FONT, FONT_HEIGHT, FONT_START


class Chip8:
    def __init__(self):
        self.memory = bytearray(4096)
        self.memory[FONT_START : FONT_START + len(FONT)] = FONT
        self.v = bytearray(16)
        self.i = 0
        self.pc = 0x200
        self.stack = [0] * 16
        self.sp = 0
        self.delay_timer = 0
        self.sound_timer = 0
        self.waiting_key = None
        self.display = bytearray(64 * 32)
        self.keypad = bytearray(16)

    def pop_stack(self):
        if self.sp <= 0:
            raise IndexError("Stack underflow!")
        self.sp -= 1
        return self.stack[self.sp]

    def push_stack(self, address):
        if self.sp >= len(self.stack):
            raise IndexError("Stack overflow!")
        self.stack[self.sp] = address
        self.sp += 1

    def load_rom(self, path):
        with open(path, "rb") as file:
            # Read data from file
            data = file.read()

        # Check if rom fits in memory
        rom_length = len(data)
        memory_length = len(self.memory) - 0x200

        if rom_length > memory_length:
            raise ValueError("ROM exceeds available memory")

        self.memory[0x200 : (0x200 + rom_length)] = data

    def fetch_opcode(self):

        # Check for out of mem bounds condition
        mem_start = 0x200
        mem_end = len(self.memory) - 1
        if self.pc < mem_start or self.pc + 1 > mem_end:
            raise IndexError("Program out of memory bounds")

        # We get 1st byte, shift to left to create space for 2nd byte and OR them
        opcode = (self.memory[self.pc] << 8) | self.memory[self.pc + 1]
        # Move PC to next 2byte instruction
        self.pc += 2
        return opcode

    def decode_execute(self, opcode):
        # Split opcode int 4 nibbles
        nibbles = (
            (opcode & 0xF000) >> 12,
            (opcode & 0x0F00) >> 8,
            (opcode & 0x00F0) >> 4,
            (opcode & 0x000F),
        )
        nn = opcode & 0x00FF
        nnn = opcode & 0x0FFF

        match nibbles:
            case (0x0, 0x0, 0xE, 0x0):  # CLS
                self.clear_screen()

            case (0x0, 0x0, 0xE, 0xE):  # Return from subroutine
                self.pc = self.pop_stack()

            case (0xA, _, _, _):  # ANNN set i to NNN
                self.i = nnn

            case (0xB, _, _, _):  # BNNN jump with an offset(v[0])
                self.pc = nnn + self.v[0]

            case (0xC, x, _, _):  # CXNN Random number
                self.v[x] = random.randint(0, 255) & nn

            case (0xF, x, 1, 0xE):  # FX1E add v[x] to i
                self.i = self.i + self.v[x]

            case (0x1, _, _, _):  # 1NNN
                self.pc = nnn

            case (0x2, _, _, _):  # 2NNN
                self.push_stack(self.pc)
                self.pc = nnn

            case (0x3, x, _, _):  #  3XNN
                if self.v[x] == nn:
                    self.pc += 2

            case (0x4, x, _, _):  #  4XNN
                if self.v[x] != nn:
                    self.pc += 2

            case (0x5, x, y, 0):  #  5XY0
                if self.v[x] == self.v[y]:
                    self.pc += 2

            case (0x6, x, _, _):  # 6XNN
                self.v[x] = nn

            case (0x7, x, _, _):  #  7XNN
                self.v[x] = (self.v[x] + nn) & 0xFF

            case (0x8, x, y, 0x0):  # 8XY0
                self.v[x] = self.v[y]

            case (0x8, x, y, 0x4):  # 8XY4
                total = self.v[x] + self.v[y]
                self.v[x] = total & 0xFF
                self.v[0xF] = 1 if total > 0xFF else 0

            case (0x8, x, y, 1):  #  8XY1 (OR)
                self.v[x] = self.v[x] | self.v[y]

            case (0x8, x, y, 2):  #  8XY2 (AND)
                self.v[x] = self.v[x] & self.v[y]

            case (0x8, x, y, 3):  #  8XY3 (XOR)
                self.v[x] = self.v[x] ^ self.v[y]

            case (0x8, x, y, 5):  #  8XY5
                result = self.v[x] - self.v[y]
                self.v[x] = result & 0xFF
                self.v[0xF] = 1 if result >= 0 else 0

            case (0x8, x, y, 7):  #  8XY7
                result = self.v[y] - self.v[x]
                self.v[x] = result & 0xFF
                self.v[0xF] = 1 if result >= 0 else 0

            case (0x8, x, y, 6):  #  8XY6 shift right
                lsb = self.v[x] & 0x01  # Isolate rightmost bit
                self.v[x] >>= 1  # Shift right by 1
                self.v[0xF] = lsb  # Set v[F] to lsb(lost in top operation)

            case (0x8, x, y, 0xE):  #  8XYE shift leftt
                msb = (self.v[x] >> 7) & 0x01  # shift rightmost bit lsb and collect
                self.v[x] = (self.v[x] << 1) & 0xFF  # Shift right by 1
                self.v[0xF] = msb  # Set v[F] to msb(lost in top operation)

            case (0xE, x, 9, 0xE):  #  EX9E skips instruction if key v[x] is pressed
                key = self.v[x] & 0x0F  # Mask to 0x0..0xF to prevent IndexError
                if self.keypad[key] == 1:
                    self.pc += 2

            case (0xE, x, 0xA, 1):  #  EXA1 skips instruction if key not v[x] is pressed
                key = self.v[x] & 0x0F  # Mask to 0x0..0xF to prevent IndexError
                if self.keypad[key] == 0:
                    self.pc += 2

            case (0xF, x, 0, 0xA):  # FX0A
                if self.waiting_key is None:
                    for i, key in enumerate(self.keypad):
                        if key == 1:
                            self.waiting_key = i
                            break

                elif self.keypad[self.waiting_key] == 0:
                    self.v[x] = self.waiting_key
                    self.waiting_key = None
                    return

                self.pc -= 2

            case (0xF, x, 0, 7):  #  FX07 sets v[x] to delay timer
                self.v[x] = self.delay_timer
            case (0xF, x, 1, 5):  #  FX15 sets delay timer to v[x]
                self.delay_timer = self.v[x]
            case (0xF, x, 1, 8):  #  FX18 sets sound timer to v[x]
                self.sound_timer = self.v[x]

            case (0xF, x, 2, 9):  #  FX29 sets i to starting point of sprite in v[x]
                self.i = FONT_START + self.v[x] * FONT_HEIGHT

            case (0xF, x, 3, 3):  #  FX33 BCD split int into seperate digits
                if self.i < 0 or self.i + 3 > len(self.memory):
                    raise IndexError("Memory out of bounds!")
                val = self.v[x]

                self.memory[self.i] = val // 100  # Hundreds (integer floor division //)
                self.memory[self.i + 1] = (val // 10) % 10  # Tens
                self.memory[self.i + 2] = val % 10  # Ones

            case (0xF, x, 5, 5):  #  FX55 store from regs to memory
                if self.i < 0 or self.i + x >= len(self.memory):
                    raise IndexError("Memory/Register out of bounds!")

                self.memory[self.i : self.i + x + 1] = self.v[0 : x + 1]

            case (0xF, x, 6, 5):  #  FX65 load from mem to registers
                if self.i < 0 or self.i + x >= len(self.memory):
                    raise IndexError("Memory/Register out of bounds!")

                self.v[0 : x + 1] = self.memory[self.i : self.i + x + 1]

            case (0xD, x, y, n):  #  DXYN Draw sprite
                self.draw_sprite(x, y, n)

            case (0x9, x, y, 0):  #  9XY0
                if self.v[x] != self.v[y]:
                    self.pc += 2

            case _:
                raise NotImplementedError(f"Opcode 0x{opcode:04X}")

    def cycle(self):
        instruction = self.fetch_opcode()
        self.decode_execute(instruction)

    def update_timers(self):
        # process delay timer
        if self.delay_timer > 0:
            self.delay_timer -= 1

        # process sound timer
        if self.sound_timer > 0:
            self.sound_timer -= 1

    def clear_screen(self):
        self.display[:] = bytes(len(self.display))  # sets to all 0s

    def draw_sprite(self, x: int, y: int, height: int):

        if self.i < 0 or self.i + height > len(self.memory):
            raise IndexError("Sprite memory out of bounds!")

        start_x = self.v[x] % 64
        start_y = self.v[y] % 32

        self.v[0xF] = 0  # reset collision flag before drawing

        for row in range(height):
            py = start_y + row

            if py >= 32:  # Clip sprites that go off the bottom edge
                break

            sprite_byte = self.memory[self.i + row]
            row_offset = py * 64  # Pre-calculate row offset once per row

            for col in range(8):  # loop through all 8 bits
                px = start_x + col

                if px >= 64:  # Clip sprites that go off the right edge
                    break

                if (sprite_byte >> (7 - col)) & 1:
                    idx = row_offset + px  # 2D (px, py) -> 1D flat index

                    if self.display[idx] == 1:
                        self.v[0xF] = 1

                    self.display[idx] ^= 1
