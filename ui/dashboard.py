import pygame
import time

BG = (10, 19, 32)
PANEL = (20, 36, 55)
WHITE = (235, 242, 250)
MUTED = (150, 170, 190)
ACCENT = (54, 170, 220)
GREEN = (65, 190, 130)
ORANGE = (240, 170, 70)
RED = (225, 90, 90)

class Dashboard:
    def __init__(self, screen):
        self.screen = screen
        self.w, self.h = screen.get_size()
        self.tab = 0
        self.font = pygame.font.SysFont("dejavusans", max(13, self.h // 22))
        self.small = pygame.font.SysFont("dejavusans", max(10, self.h // 29))
        self.title = pygame.font.SysFont("dejavusans", max(18, self.h // 15), bold=True)

    def next_tab(self):
        self.tab = (self.tab + 1) % 3

    def previous_tab(self):
        self.tab = (self.tab - 1) % 3

    def text(self, x, y, value, font=None, color=WHITE):
        surf = (font or self.font).render(str(value), True, color)
        self.screen.blit(surf, (x, y))

    def panel(self, x, y, w, h):
        pygame.draw.rect(self.screen, PANEL, (x, y, w, h), border_radius=9)

    def header(self, status):
        self.screen.fill(BG)
        self.text(12, 8, "AgriIntellect", self.title)
        self.text(self.w - 190, 13, status[:27], self.small, GREEN if "Receiving" in status else ORANGE)
        y = max(40, self.h // 7)
        labels = ["SOIL PROFILE", "CROP RECOMMENDATION", "ALGORITHM ANALYSIS"]
        tab_w = self.w // 3
        for i, label in enumerate(labels):
            r = pygame.Rect(i * tab_w + 4, y, tab_w - 8, 27)
            pygame.draw.rect(self.screen, ACCENT if i == self.tab else PANEL, r, border_radius=5)
            self.text(r.x + 7, r.y + 5, label, self.small)
        return y + 36

    def draw(self, raw, profile, rankings, fusion_status, serial_status, now):
        y0 = self.header(serial_status.get("state", "Disconnected"))
        if self.tab == 0:
            self.draw_profile(y0, raw, profile, fusion_status, serial_status, now)
        elif self.tab == 1:
            self.draw_crops(y0, profile, rankings)
        else:
            self.draw_algorithms(y0, profile, rankings, fusion_status)

        self.text(10, self.h - 18, "Keys: 1/2/3 select tab | Left/Right change tab | Q quit", self.small, MUTED)

    def draw_profile(self, y, raw, p, fusion, serial, now):
        if not p:
            self.text(18, y + 20, "Waiting for sensor data from Arduino USB serial...", self.font, ORANGE)
            self.text(18, y + 55, "Check /dev/ttyUSB0 and confirm Arduino sends one JSON line per reading.", self.small)
            return
        gap = 8
        col = (self.w - 3 * gap) // 2
        row_h = max(56, (self.h - y - 40) // 3)
        items = [
            ("AIR TEMPERATURE", p.get("air_temperature_c"), "°C"),
            ("RELATIVE HUMIDITY", p.get("relative_humidity_pct"), "%"),
            ("PROBE TEMPERATURE", p.get("probe_temperature_c"), "°C"),
            ("HUMIDITY INDICATOR", p.get("estimated_moisture_pct"), "%"),
            ("NITROGEN (N)", p.get("npk", {}).get("nitrogen"), ""),
            ("PHOSPHORUS (P)", p.get("npk", {}).get("phosphorus"), ""),
        ]
        for i, (label, value, unit) in enumerate(items):
            x = gap + (i % 2) * (col + gap)
            yy = y + (i // 2) * (row_h + 5)
            self.panel(x, yy, col, row_h)
            self.text(x + 10, yy + 6, label, self.small, MUTED)
            val = "Unavailable" if value is None else f"{value:.1f} {unit}"
            self.text(x + 10, yy + 26, val, self.font, WHITE)
        # Potassium and fusion diagnostics in footer strip.
        yy = y + 3 * (row_h + 5)
        if yy < self.h - 27:
            self.panel(gap, yy, self.w - 2 * gap, max(28, self.h - yy - 27))
            k = p.get("npk", {}).get("potassium")
            self.text(14, yy + 4, f"POTASSIUM (K): {k if k is not None else 'Unavailable'}", self.small)
            rej = fusion.get("rejected", [])
            self.text(14, yy + 20, "Rejected: " + (", ".join(rej[:3]) if rej else "None"), self.small, GREEN if not rej else ORANGE)

    def draw_crops(self, y, p, rankings):
        self.text(14, y, "TOP CROP SUITABILITY RANKING", self.font, ACCENT)
        self.text(14, y + 27, "Scores are relative rankings from the current profile, not yield predictions.", self.small, MUTED)
        if not rankings:
            self.text(14, y + 65, "No crop currently passes the temperature / humidity constraints.", self.small, ORANGE)
            self.text(14, y + 90, "Change the environment or review the crop reference ranges.", self.small)
            return
        yy = y + 57
        line_h = max(24, (self.h - yy - 35) // min(7, len(rankings)))
        for i, item in enumerate(rankings[:7]):
            self.panel(10, yy, self.w - 20, line_h - 3)
            self.text(20, yy + 3, f"{i+1}. {item['crop']}", self.font)
            self.text(self.w - 105, yy + 4, f"{item['suitability']:.1f}%", self.font, GREEN if i == 0 else WHITE)
            yy += line_h

    def draw_algorithms(self, y, p, rankings, fusion):
        self.text(14, y, "ALGORITHM PIPELINE", self.font, ACCENT)
        lines = [
            "1. Range validation: reject impossible / missing sensor values.",
            "2. Cross-sensor consensus: compare the three DHT11 readings.",
            "3. Rolling median: smooth short-term measurement noise.",
            "4. Sensor fusion: calculate a robust temperature and humidity estimate.",
            "5. Constraint filtering: remove crops outside climate reference ranges.",
            "6. TOPSIS: rank feasible crops across temperature, humidity and NPK.",
            "7. Sensitivity: recompute rankings when live inputs change.",
        ]
        yy = y + 34
        for line in lines:
            self.text(14, yy, line, self.small)
            yy += max(23, self.h // 15)
        yy += 4
        self.panel(10, yy, self.w - 20, max(55, self.h - yy - 30))
        self.text(18, yy + 6, "DATA QUALITY", self.small, ACCENT)
        self.text(18, yy + 25, fusion.get("message", "Waiting for readings"), self.small)
        rejected = fusion.get("rejected", [])
        self.text(18, yy + 43, "Rejected fields: " + (", ".join(rejected[:4]) if rejected else "None"), self.small, ORANGE if rejected else GREEN)
