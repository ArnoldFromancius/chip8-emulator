from src.cpu import Chip8


def main():
    vm = Chip8()
    vm.load_rom("roms/oversized.ch8")

    print(vm.memory[0x200:0x206].hex())
    print(len(vm.memory))
    print(hex(vm.pc))


if __name__ == "__main__":
    main()
