class Chip8:
    def __init__(self):
        self.memory = bytearray(4096)
        self.v = bytearray(16)
        self.i = 0
        self.pc = 0x200
        self.stack = [0] * 16
        self.sp = 0
        self.delay_timer = 0
        self.sound_timer = 0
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
            case (0x0, 0x0, 0xE, 0x0):
                self.clear_screen()

            case (0x0, 0x0, 0xE, 0xE):  # Return from subroutine
                self.pc = self.pop_stack()

            case (0x1, _, _, _):  # 1NNN
                self.pc = nnn

            case (0x2, _, _, _):  # 2NNN
                self.push_stack(self.pc)
                self.pc = nnn

            case (0x3, x, _, _):  #  3XNN
                if self.v[x] == nn:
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

            case _:
                raise NotImplementedError(f"Opcode 0x{opcode:04X}")

    def clear_screen(self):
        self.display[:] = bytes(len(self.display))  # sets to all 0s
