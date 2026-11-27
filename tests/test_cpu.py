import pytest

from src.cpu import Chip8


def test_clear_screen():
    vm = Chip8()
    vm.display[0] = 1
    vm.display[100] = 1
    vm.display[-1] = 1

    vm.decode_execute(0x00E0)

    assert all(pixel == 0 for pixel in vm.display)
    assert len(vm.display) == 64 * 32


def test_load_register():
    vm = Chip8()
    vm.decode_execute(0x6A42)

    assert vm.v[0xA] == 0x42


def test_add_register():
    vm = Chip8()
    vm.v[3] = 20  # set initial value
    vm.decode_execute(0x730A)  # add A(10) to v[3]

    assert vm.v[0x3] == 0x1E  # should get 30


def test_register_overflow():
    vm = Chip8()
    vm.v[3] = 250
    vm.v[0xF] = 1  # The last register, should not be modified
    vm.decode_execute(0x730A)

    assert vm.v[0x3] == 4
    assert vm.v[0xF] == 1


def test_copy_register():
    vm = Chip8()
    vm.v[0x4] = 42  # initial state
    vm.decode_execute(0x8340)  # copies from v[4] to v[3]

    assert vm.v[0x4] == 42
    assert vm.v[0x3] == 42


def test_add_without_carry():
    vm = Chip8()
    vm.v[0x3] = 20
    vm.v[0x4] = 30
    vm.v[0xF] = 1  # serves as carry flag
    vm.decode_execute(0x8344)

    assert vm.v[0x3] == 50
    assert vm.v[0xF] == 0


def test_add_with_carry():
    vm = Chip8()
    vm.v[0x3] = 250
    vm.v[0x4] = 10
    vm.decode_execute(0x8344)

    assert vm.v[0x3] == 4
    assert vm.v[0xF] == 1


def test_carry_flag_aliasing():
    vm = Chip8()
    vm.v[0x4] = 10
    vm.v[0xF] = 250
    vm.decode_execute(0x8F44)

    assert vm.v[0xF] == 1


def test_jump():
    vm = Chip8()
    vm.pc = 0x200  # manually setting since fetch() is bypassed
    vm.decode_execute(0x1300)

    assert vm.pc == 0x300


def test_skip_equal():
    vm = Chip8()
    vm.pc = 0x202  # manually setting since fetch() is bypassed
    vm.v[0x3] = 0x42
    vm.decode_execute(0x3342)

    assert vm.pc == 0x204


def test_skip_not_equal():
    vm = Chip8()
    vm.pc = 0x202  # manually setting since fetch() is bypassed
    vm.v[0x3] = 0x43
    vm.decode_execute(0x3342)

    assert vm.pc == 0x202


def test_subroutine_call():
    vm = Chip8()
    vm.pc = 0x202
    vm.sp = 0
    vm.decode_execute(0x2300)

    assert vm.pc == 0x300
    assert vm.sp == 1
    assert vm.stack[0x0] == 0x202


def test_subroutine_return():
    vm = Chip8()
    vm.pc = 0x302
    vm.sp = 1
    vm.stack[0x0] = 0x202
    vm.decode_execute(0x00EE)

    assert vm.pc == 0x202
    assert vm.sp == 0


def test_stack_overflow():
    vm = Chip8()
    vm.sp = 16
    with pytest.raises(IndexError, match="Stack overflow!"):
        vm.push_stack(0xA)
    assert vm.sp == 16


def test_stack_underflow():
    vm = Chip8()
    vm.sp = 0
    with pytest.raises(IndexError, match="Stack underflow!"):
        vm.pop_stack()

    assert vm.sp == 0


def test_nested_subroutine_calls():
    vm = Chip8()

    vm.pc = 0x202
    vm.decode_execute(0x2300)
    assert vm.pc == 0x300
    assert vm.sp == 1

    vm.pc = 0x302
    vm.decode_execute(0x2400)
    assert vm.pc == 0x400
    assert vm.sp == 2
    assert vm.stack[0x0] == 0x202
    assert vm.stack[0x1] == 0x302

    vm.decode_execute(0x00EE)
    assert vm.pc == 0x302
    assert vm.sp == 1

    vm.decode_execute(0x00EE)
    assert vm.pc == 0x202
    assert vm.sp == 0
