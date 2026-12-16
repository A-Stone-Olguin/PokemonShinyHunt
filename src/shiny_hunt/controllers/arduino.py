from shiny_hunt.controllers.controller import Controller
from shiny_hunt.hardware.arduino import ArduinoConnector


class ArduinoController(Controller):
  def __init__(self, connector: ArduinoConnector):
    self.connector = connector
    connector.connect()

  def press(self, button: str):
    self.connector.send(f"PRESS_{button}")

  def stick(self, direction: str):
    self.connector.send(f"STICK_{direction}")

  def release(self, button: str):
    self.connector.send(f"RELEASE_{button}")

  def ping(self):
    self.connector.send("PING")
