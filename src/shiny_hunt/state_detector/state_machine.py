from enum import Enum, auto
import time
from shiny_hunt.controllers.arduino import ArduinoController

class GameState(Enum):
  UNKNOWN = auto()
  RESETTING = auto()
  PROFILE_SELECT = auto()
  OVERWORLD = auto()
  POKEMON = auto()
  SHINY_FOUND = auto()


class StateMachine:
  def __init__(self, controller: ArduinoController):
    self.state = GameState.UNKNOWN
    self.controller = controller
    self.last_action_time = 0
    self.overworld_set = 0
    self.reset_timer = 0

  def run(self, observations: dict[str, bool]):
    new_state = self.determine_state(observations)

    if new_state != self.state:
      self.state = new_state

    self.run_state_action()
    return self.state

  def determine_state(self, observations: dict[str, bool]) -> GameState:
    # If we have been in a reset for over 2 minutes, we have found the shiny probably
    if (time.monotonic() - self.reset_timer >= 120) and self.reset_timer != 0:
      return GameState.SHINY_FOUND

    if observations.get("profile", False) and observations.get("mystery_gift", False):
      return GameState.PROFILE_SELECT

    if self.state != GameState.PROFILE_SELECT and observations.get("pokemon", False):
      return GameState.POKEMON

    return self.state

  def run_state_action(self):
    now = time.monotonic()
    if self.state == GameState.PROFILE_SELECT:
      if now - self.last_action_time >= 3:
        print("PUSH A")
        self.controller.press_a()
        self.last_action_time = now
      return
    
    if self.state == GameState.POKEMON:
      if now - self.last_action_time >= 3:
        print("FOUND MATCH, RESETTING")
        self.controller.press_start()
        self.last_action_time = now
        self.state = GameState.PROFILE_SELECT
        self.reset_timer = now
      return

    if self.state == GameState.SHINY_FOUND:
      print("WOOOHOOO SHINY FOUND!!!")
      return
