from src.cpu import Chip8


def main():
    vm = Chip8()
    vm.load_rom("roms/test.ch8")

    for _ in range(3):
        opcode = vm.fetch_opcode()
        print(f"Opcode: {opcode:04X}, PC: {vm.pc:04X}")


if __name__ == "__main__":
    main()
