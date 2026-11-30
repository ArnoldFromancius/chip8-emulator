import argparse
import time

from src.constants import CPU_FREQUENCY, TIMER_FREQUENCY
from src.cpu import Chip8
from src.frontend import Frontend


def main():
    parser = argparse.ArgumentParser(description="CHIP-8 Emulator")
    parser.add_argument("rom", help="Path to CHIP-8 ROM")
    args = parser.parse_args()

    vm = Chip8()
    vm.load_rom(args.rom)

    frontend = Frontend()

    cpu_interval = 1 / CPU_FREQUENCY
    timer_interval = 1 / TIMER_FREQUENCY
    render_interval = 1 / 60

    cpu_accumulator = 0.0
    timer_accumulator = 0.0
    render_accumulator = 0.0

    last_time = time.perf_counter()

    try:
        while frontend.process_events(vm.keypad):
            current_time = time.perf_counter()
            delta_time = current_time - last_time
            last_time = current_time

            cpu_accumulator += delta_time
            timer_accumulator += delta_time
            render_accumulator += delta_time

            # Execute CPU instructions
            while cpu_accumulator >= cpu_interval:
                vm.cycle()
                cpu_accumulator -= cpu_interval

            # Update timers
            while timer_accumulator >= timer_interval:
                vm.update_timers()
                timer_accumulator -= timer_interval

            # Update sound
            frontend.update_sound(vm.sound_timer)

            # Render display at 60 FPS
            if render_accumulator >= render_interval:
                frontend.render(vm.display)
                render_accumulator %= render_interval

            time.sleep(0.001)

    except KeyboardInterrupt:
        print("Emulator stopped.")

    finally:
        frontend.close()


if __name__ == "__main__":
    main()
