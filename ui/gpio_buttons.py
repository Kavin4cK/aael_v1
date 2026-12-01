from config import BUTTON_PREVIOUS_BCM, BUTTON_NEXT_BCM

class GPIOButtons:
    def __init__(self):
        self.GPIO = None
        self.prev_pin = BUTTON_PREVIOUS_BCM
        self.next_pin = BUTTON_NEXT_BCM
        self.prev_was_down = False
        self.next_was_down = False
        if self.prev_pin is not None or self.next_pin is not None:
            try:
                from gpiozero import Button
                self.prev = Button(self.prev_pin, pull_up=True) if self.prev_pin is not None else None
                self.next = Button(self.next_pin, pull_up=True) if self.next_pin is not None else None
            except Exception:
                self.prev = self.next = None
        else:
            self.prev = self.next = None

    def poll(self):
        if self.next and self.next.is_pressed:
            if not self.next_was_down:
                self.next_was_down = True
                return "next"
        else:
            self.next_was_down = False
        if self.prev and self.prev.is_pressed:
            if not self.prev_was_down:
                self.prev_was_down = True
                return "previous"
        else:
            self.prev_was_down = False
        return None

    def close(self):
        for b in (self.prev, self.next):
            if b:
                b.close()
