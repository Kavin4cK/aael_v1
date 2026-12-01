import json
import threading
import time
import serial
from serial.tools import list_ports
from config import SERIAL_PORT, BAUD_RATE

class SerialReader:
    def __init__(self):
        self._latest = None
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._state = "Waiting for Arduino"
        self._port = None
        self._error = ""

    def _find_port(self):
        if SERIAL_PORT:
            try:
                s = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
                return s, SERIAL_PORT
            except (serial.SerialException, OSError):
                pass
        for p in list_ports.comports():
            try:
                s = serial.Serial(p.device, BAUD_RATE, timeout=1)
                return s, p.device
            except (serial.SerialException, OSError):
                continue
        return None, None

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        while not self._stop.is_set():
            ser, port = self._find_port()
            if ser is None:
                self._state = "Arduino not found"
                time.sleep(2)
                continue
            self._port = port
            self._state = "Connected: " + port
            self._error = ""
            try:
                # Arduino resets when serial port opens; allow it to restart.
                time.sleep(2)
                ser.reset_input_buffer()
                while not self._stop.is_set():
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                        if isinstance(obj, dict):
                            obj["_received_at"] = time.time()
                            with self._lock:
                                self._latest = obj
                            self._state = "Receiving data"
                    except json.JSONDecodeError:
                        self._error = "Received a non-JSON serial line"
            except (serial.SerialException, OSError) as exc:
                self._error = str(exc)
                self._state = "Serial disconnected"
            finally:
                try:
                    ser.close()
                except Exception:
                    pass
            time.sleep(1)

    def latest(self):
        with self._lock:
            return dict(self._latest) if self._latest else None

    def status(self):
        return {"state": self._state, "port": self._port, "error": self._error}

    def stop(self):
        self._stop.set()
