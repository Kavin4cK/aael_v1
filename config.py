# AgriIntellect Raspberry Pi configuration
SERIAL_PORT = "/dev/ttyUSB0"   # Change to /dev/ttyUSB1 if required
BAUD_RATE = 115200

# Most GPIO SPI TFTs expose a framebuffer such as /dev/fb1 after their
# driver is installed. Set to None to use the active X desktop instead.
FRAMEBUFFER = "/dev/fb1"
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 320
FPS = 10

# Optional physical navigation buttons, wired from GPIO pin to GND.
# BCM numbering. Leave as None if you do not install buttons.
BUTTON_PREVIOUS_BCM = None   # e.g. 17
BUTTON_NEXT_BCM = None       # e.g. 27

HISTORY_LENGTH = 15
STALE_AFTER_SECONDS = 12
