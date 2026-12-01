import os
import time
import threading
import pygame

from config import FRAMEBUFFER, SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from hardware.serial_reader import SerialReader
from processing.fusion import SensorFusion
from algorithms.soil_profile import build_profile
from algorithms.crop_ranking import recommend
from ui.dashboard import Dashboard
from ui.gpio_buttons import GPIOButtons

def main():
    # Direct framebuffer rendering for a GPIO TFT. The TFT's kernel driver
    # must already be configured and expose the framebuffer device.
    if FRAMEBUFFER and os.path.exists(FRAMEBUFFER):
        os.environ["SDL_VIDEODRIVER"] = "fbcon"
        os.environ["SDL_FBDEV"] = FRAMEBUFFER
        os.environ["SDL_NOMOUSE"] = "1"

    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("AgriIntellect - Soil Intelligence")

    reader = SerialReader()
    reader.start()

    fusion = SensorFusion()
    dashboard = Dashboard(screen)
    buttons = GPIOButtons()
    clock = pygame.time.Clock()

    latest_profile = {}
    latest_rankings = []
    last_processed = 0
    running = True

    while running:
        now = time.time()
        raw = reader.latest()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_RIGHT, pygame.K_PAGEDOWN):
                    dashboard.next_tab()
                elif event.key in (pygame.K_LEFT, pygame.K_PAGEUP):
                    dashboard.previous_tab()
                elif event.key == pygame.K_1:
                    dashboard.tab = 0
                elif event.key == pygame.K_2:
                    dashboard.tab = 1
                elif event.key == pygame.K_3:
                    dashboard.tab = 2
                elif event.key == pygame.K_r:
                    # Recalculate immediately from the latest accepted profile.
                    last_processed = 0

        button_action = buttons.poll()
        if button_action == "next":
            dashboard.next_tab()
        elif button_action == "previous":
            dashboard.previous_tab()

        if raw and raw.get("_received_at", 0) != last_processed:
            accepted = fusion.process(raw)
            if accepted:
                latest_profile = build_profile(accepted, fusion.status())
                latest_rankings = recommend(latest_profile)
                last_processed = raw.get("_received_at", 0)

        serial_status = reader.status()
        dashboard.draw(
            raw=raw,
            profile=latest_profile,
            rankings=latest_rankings,
            fusion_status=fusion.status(),
            serial_status=serial_status,
            now=now,
        )
        pygame.display.flip()
        clock.tick(FPS)

    reader.stop()
    buttons.close()
    pygame.quit()

if __name__ == "__main__":
    main()
