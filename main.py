import time

from src.constants import CPU_FREQUENCY, TIMER_FREQUENCY
from src.cpu import Chip8


def main():
    vm = Chip8()
    vm.load_rom("roms/loop.ch8")

    cpu_interval = 1 / CPU_FREQUENCY
    timer_interval = 1 / TIMER_FREQUENCY

    cpu_accumulator = 0.0
    timer_accumulator = 0.0

    last_time = time.perf_counter()

    try:
        while True:
            current_time = time.perf_counter()
            delta_time = current_time - last_time
            last_time = current_time

            cpu_accumulator += delta_time
            timer_accumulator += delta_time

            # Execute CPU instructions
            while cpu_accumulator >= cpu_interval:
                vm.cycle()
                cpu_accumulator -= cpu_interval

            # Update timers
            while timer_accumulator >= timer_interval:
                vm.update_timers()
                timer_accumulator -= timer_interval

            time.sleep(0.001)  # prevents loop from holding cpu uneccessarily

    except KeyboardInterrupt:
        print("Emulator stopped.")


if __name__ == "__main__":
    main()
