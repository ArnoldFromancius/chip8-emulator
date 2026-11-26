from src.cpu import Chip8


def test_clear_screen():
    vm = Chip8()
    vm.display[0] = 1
    vm.display[100] = 1
    vm.display[-1] = 1

    vm.decode_execute(0x00E0)

    assert all(pixel == 0 for pixel in vm.display)
    assert len(vm.display) == 64 * 32
