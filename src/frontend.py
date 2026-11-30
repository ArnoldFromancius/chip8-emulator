
from array import array

import pygame

from src.constants import DISPLAY_HEIGHT, DISPLAY_SCALE, DISPLAY_WIDTH

KEY_MAP = {
    pygame.K_1: 0x1,
    pygame.K_2: 0x2,
    pygame.K_3: 0x3,
    pygame.K_4: 0xC,
    pygame.K_q: 0x4,
    pygame.K_w: 0x5,
    pygame.K_e: 0x6,
    pygame.K_r: 0xD,
    pygame.K_a: 0x7,
    pygame.K_s: 0x8,
    pygame.K_d: 0x9,
    pygame.K_f: 0xE,
    pygame.K_z: 0xA,
    pygame.K_x: 0x0,
    pygame.K_c: 0xB,
    pygame.K_v: 0xF,
}


class Frontend:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()

        self.screen = pygame.display.set_mode(
            (
                DISPLAY_WIDTH * DISPLAY_SCALE,
                DISPLAY_HEIGHT * DISPLAY_SCALE,
            )
        )

        pygame.display.set_caption("CHIP-8 Emulator")

        self.sound_channel = None
        self.beep = None

        if pygame.mixer.get_init() == (44100, -16, 1):
            self.beep = self.create_beep()
        else:
            print("Audio unavailable. Running without sound.")

    def render(self, display):
        self.screen.fill((0, 0, 0))

        for y in range(DISPLAY_HEIGHT):
            for x in range(DISPLAY_WIDTH):
                if display[y * DISPLAY_WIDTH + x]:
                    pygame.draw.rect(
                        self.screen,
                        (255, 255, 255),
                        (
                            x * DISPLAY_SCALE,
                            y * DISPLAY_SCALE,
                            DISPLAY_SCALE,
                            DISPLAY_SCALE,
                        ),
                    )

        pygame.display.flip()

    def process_events(self, keypad):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if event.key in KEY_MAP:
                    keypad[KEY_MAP[event.key]] = 1

            elif event.type == pygame.KEYUP:
                if event.key in KEY_MAP:
                    keypad[KEY_MAP[event.key]] = 0

            elif event.type == pygame.WINDOWFOCUSLOST:
                keypad[:] = bytes(len(keypad))

        return True

    def create_beep(self):
        sample_rate = 44100
        frequency = 440
        amplitude = 4000

        samples = array(
            "h",
            (
                amplitude
                if (i * frequency * 2 // sample_rate) % 2 == 0
                else -amplitude
                for i in range(sample_rate)
            ),
        )

        return pygame.mixer.Sound(buffer=samples.tobytes())

    def update_sound(self, sound_timer):
        if self.beep is None:
            return

        if sound_timer > 0:
            if self.sound_channel is None or not self.sound_channel.get_busy():
                self.sound_channel = self.beep.play(loops=-1)

        elif self.sound_channel is not None:
            self.sound_channel.stop()
            self.sound_channel = None

    def close(self):
        pygame.quit()
