class Chip8:
    def __init__(self):
        self.memory = bytearray(4096)
        self.v = bytearray(16)
        self.i = 0
        self.pc = 0x200
        self.stack = [0] * 16
        self.stack_pointer = 0
        self.delay_timer = 0
        self.sound_timer = 0
        self.display = bytearray(64 * 32)
        self.keypad = bytearray(16)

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
