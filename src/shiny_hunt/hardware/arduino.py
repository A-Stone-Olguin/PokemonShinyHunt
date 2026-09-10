import serial
import time

class ArduinoConnector:
  def __init__(self, port: str, baudrate: int = 115200):
    self.port = port
    self.baudrate = baudrate
    self.serial = None

  def connect(self):
    self.serial = serial.Serial(
      self.port,
      self.baudrate,
      timeout=1,
    )
    # Opening the serial port resets most Arduino boards.
    time.sleep(2)

    # Consume anything produced during startup, including "READY".
    self.serial.reset_input_buffer()

  def disconnect(self):
    if self.serial and self.serial.is_open:
      self.serial.close()

  def send(self, command: str):
    if not self.serial or not self.serial.is_open:
      raise RuntimeError("Arduino is not connected")

    self.serial.write(f"{command}\n".encode())

    response = self.read()

    if not response:
      raise RuntimeError(
        f"Arudino did not respond to command: {command}"
      )

    if response.startswith("ERR"):
      raise RuntimeError(
        f"Arudino rejected command {command}: {response}"
      )

    expected = f"OK {command}"

    if response != expected:
      raise RuntimeError(
        f"Unexpected Arduino response. "
        f"Expected {expected!r}, got {response!r}"
      )

  def read(self):
    if not self.serial or not self.serial.is_open:
      raise RuntimeError("Arduino is not connected")

    return self.serial.readline().decode().strip()