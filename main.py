from src.cpu import Chip8


def main():
    vm = Chip8()
    vm.load_rom("roms/test.ch8")

    for _ in range(2):
        opcode = vm.fetch_opcode()
        vm.decode_execute(opcode)

    print(list(vm.v))
    print(hex(vm.pc))


if __name__ == "__main__":
    main()
