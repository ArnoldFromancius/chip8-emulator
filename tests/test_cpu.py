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


def test_4xnn_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 0x43
    vm.decode_execute(0x4342)

    assert vm.pc == 0x204


def test_4xnn_no_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 0x42
    vm.decode_execute(0x4342)

    assert vm.pc == 0x202


def test_5xy0_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 20
    vm.v[4] = 20
    vm.decode_execute(0x5340)
    assert vm.pc == 0x204


def test_5xy0_no_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 20
    vm.v[4] = 30
    vm.decode_execute(0x5340)

    assert vm.pc == 0x202


def test_9xy0_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 20
    vm.v[4] = 30
    vm.decode_execute(0x9340)

    assert vm.pc == 0x204


def test_9xy0_no_skip():
    vm = Chip8()
    vm.pc = 0x202
    vm.v[3] = 20
    vm.v[4] = 20
    vm.decode_execute(0x9340)

    assert vm.pc == 0x202


def test_bitwise_or():
    vm = Chip8()
    vm.v[3] = 0xAC
    vm.v[4] = 0xCA
    vm.decode_execute(0x8341)

    assert vm.v[3] == 0xEE
    assert vm.v[4] == 0xCA


def test_bitwise_and():
    vm = Chip8()
    vm.v[3] = 0xAC
    vm.v[4] = 0xCA
    vm.decode_execute(0x8342)

    assert vm.v[3] == 0x88
    assert vm.v[4] == 0xCA


def test_bitwise_xor():
    vm = Chip8()
    vm.v[3] = 0xAC
    vm.v[4] = 0xCA
    vm.decode_execute(0x8343)

    assert vm.v[3] == 0x66
    assert vm.v[4] == 0xCA


def test_subtract_with_borrow():
    vm = Chip8()
    vm.v[3] = 10
    vm.v[4] = 30
    vm.v[0xF] = 1
    vm.decode_execute(0x8345)

    assert vm.v[3] == 236
    assert vm.v[0xF] == 0


def test_subtract_without_borrow():
    vm = Chip8()
    vm.v[3] = 30
    vm.v[4] = 10
    vm.decode_execute(0x8345)

    assert vm.v[3] == 20
    assert vm.v[0xF] == 1


def test_subtract_equal():
    vm = Chip8()
    vm.v[3] = 30
    vm.v[4] = 30
    vm.decode_execute(0x8345)

    assert vm.v[3] == 0
    assert vm.v[0xF] == 1


def test_reverse_subtract_with_borrow():
    vm = Chip8()
    vm.v[3] = 30
    vm.v[4] = 10
    vm.v[0xF] = 1
    vm.decode_execute(0x8347)

    assert vm.v[3] == 236
    assert vm.v[0xF] == 0


def test_reverse_subtract_without_borrow():
    vm = Chip8()
    vm.v[3] = 10
    vm.v[4] = 30
    vm.decode_execute(0x8347)

    assert vm.v[3] == 20
    assert vm.v[0xF] == 1


def test_reverse_subtract_equal():
    vm = Chip8()
    vm.v[3] = 30
    vm.v[4] = 30
    vm.decode_execute(0x8347)

    assert vm.v[3] == 0
    assert vm.v[0xF] == 1


def test_subtract_aliasing1():
    vm = Chip8()
    vm.v[4] = 10
    vm.v[0xF] = 30
    vm.decode_execute(0x8F45)

    assert vm.v[0xF] == 1


def test_subtract_aliasing2():
    vm = Chip8()
    vm.v[4] = 10
    vm.v[0xF] = 30
    vm.decode_execute(0x8F47)

    assert vm.v[0xF] == 0


def test_rshift_lsb_set():
    vm = Chip8()
    vm.v[3] = 0xB3
    vm.v[0xF] = 0
    vm.decode_execute(0x8346)

    assert vm.v[3] == 0x59
    assert vm.v[0xF] == 1


def test_rshift_lsb_clear():
    vm = Chip8()
    vm.v[3] = 0xB2
    vm.v[0xF] = 1
    vm.decode_execute(0x8346)

    assert vm.v[3] == 0x59
    assert vm.v[0xF] == 0


def test_lshift_msb_set():
    vm = Chip8()
    vm.v[3] = 0xB3
    vm.v[0xF] = 0
    vm.decode_execute(0x834E)

    assert vm.v[3] == 0x66
    assert vm.v[0xF] == 1


def test_lshift_msb_clear():
    vm = Chip8()
    vm.v[3] = 0x33
    vm.v[0xF] = 1
    vm.decode_execute(0x834E)

    assert vm.v[3] == 0x66
    assert vm.v[0xF] == 0


def test_shift_aliasing1():
    vm = Chip8()
    vm.v[0xF] = 0xB3
    vm.decode_execute(0x8F46)

    assert vm.v[0xF] == 1


def test_shift_aliasing2():
    vm = Chip8()
    vm.v[0xF] = 0xB3
    vm.decode_execute(0x8F4E)

    assert vm.v[0xF] == 1


def test_load_index():
    vm = Chip8()
    vm.decode_execute(0xA350)

    assert vm.i == 0x350


def test_add_to_index():
    vm = Chip8()
    vm.v[3] = 5
    vm.i = 0x350
    vm.v[0xF] = 9  # to make sure its not altered
    vm.decode_execute(0xF31E)

    assert vm.i == 0x355
    assert vm.v[3] == 5
    assert vm.v[0xF] == 9  # verifying if unchanged


def test_jump_with_offset():
    vm = Chip8()
    vm.v[0] = 6
    vm.v[3] = 9  # to make sure it's not altered
    vm.decode_execute(0xB300)

    assert vm.pc == 0x306
    assert vm.v[3] == 9  # verifying if unchanged


def test_jump_with_zero_offset():
    vm = Chip8()
    vm.v[0] = 0
    vm.decode_execute(0xB300)

    assert vm.pc == 0x300


def test_store_registers():
    vm = Chip8()
    vm.i = 0x350
    vm.v[0] = 10
    vm.v[1] = 20
    vm.v[2] = 30
    vm.v[3] = 40
    vm.v[4] = 99  # to check that next register is not affected
    vm.decode_execute(0xF355)

    assert vm.i == 0x350
    assert vm.memory[0x350] == 10
    assert vm.memory[0x351] == 20
    assert vm.memory[0x352] == 30
    assert vm.memory[0x353] == 40
    assert vm.v[4] == 99  # confirm not altered
    assert len(vm.memory) == 4096
    assert vm.v[0:4] == bytes([10, 20, 30, 40])


def test_load_registers():
    vm = Chip8()
    vm.i = 0x350
    vm.memory[0x350] = 10
    vm.memory[0x351] = 20
    vm.memory[0x352] = 30
    vm.memory[0x353] = 40
    vm.v[4] = 99  # to check that next register is not affected
    vm.decode_execute(0xF365)

    assert vm.i == 0x350
    assert vm.memory[0x350] == 10
    assert vm.memory[0x351] == 20
    assert vm.memory[0x352] == 30
    assert vm.memory[0x353] == 40
    assert vm.v[4] == 99  # should not be altered
    assert len(vm.v) == 16
    assert vm.v[0:4] == bytes([10, 20, 30, 40])


def test_store_bounds_check():
    vm = Chip8()
    vm.i = 0xFFC
    vm.decode_execute(0xF355)  # valid since 4 bytes fit till last mem addr

    vm.i = 0xFFD  # out of bounds past last mem addr
    with pytest.raises(IndexError, match="out of bounds"):
        vm.decode_execute(0xF355)


def test_load_bounds_check():
    vm = Chip8()
    vm.i = 0xFFC
    vm.decode_execute(0xF365)  # valid since 4 bytes fit till last mem addr

    vm.i = 0xFFD  # out of bounds past last mem addr
    with pytest.raises(IndexError, match="out of bounds"):
        vm.decode_execute(0xF365)
