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
