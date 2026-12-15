from enum import Enum, auto
import time
from shiny_hunt.controllers.arduino import ArduinoController
import cv2
from datetime import datetime
from pathlib import Path
from shiny_hunt.region.region import RegionManager


class GameState(Enum):
  UNKNOWN = auto()
  RESETTING = auto()
  PROFILE_SELECT = auto()
  OVERWORLD = auto()
  POKEMON = auto()
  SHINY_FOUND = auto()


class StateMachine:
  def __init__(self, controller: ArduinoController, rm: RegionManager):
    self.state = GameState.UNKNOWN
    self.controller = controller
    self.last_action_time = 0
    self.overworld_set = 0
    self.region_manager = rm

  def run(self, observations: dict[str, bool], frame):
    new_state = self.determine_state(observations)

    if new_state != self.state:
      self.state = new_state

    self.run_state_action(frame)
    return self.state

  def determine_state(self, observations: dict[str, bool]) -> GameState:
    # If we have been in overworld for over a minute, we have found the shiny probably
    if (time.monotonic() - self.overworld_set >= 60) and self.overworld_set != 0:
      return GameState.SHINY_FOUND

    if (
        self.state in (GameState.UNKNOWN, GameState.RESETTING)
        and observations.get("profile", False)
        # and observations.get("mystery_gift", False)
    ):
      return GameState.PROFILE_SELECT

    if self.state == GameState.OVERWORLD and observations.get("pokemon", False):
      return GameState.POKEMON

    return self.state

  def run_state_action(self, frame):
    now = time.monotonic()
    logTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if self.state == GameState.PROFILE_SELECT:
      if now - self.last_action_time >= 3:
        self.state = GameState.OVERWORLD
        print(logTime, "PUSH A")
        self.controller.press_a()
        self.last_action_time = now
      return

    if self.state == GameState.OVERWORLD:
      self.overworld_set = now
      return

    if self.state == GameState.RESETTING:
      if now - self.last_action_time >= 9:
        print(logTime, "RESET PUSH A")
        self.controller.press_a()
        self.last_action_time = now
        # self.overworld_set = 0
      return

    if self.state == GameState.POKEMON:
      if now - self.last_action_time >= 3:
        print(logTime, "FOUND MATCH, RESETTING")
        self.state = GameState.RESETTING
        self.controller.press_start()
        self.last_action_time = now


        # Save the frame before resetting
        region = self.region_manager.get("pokemon")
        crop = region.crop(frame)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output_dir = Path("./debug/resets")

        cv2.imwrite(
          str(output_dir / f"{timestamp}.png"),
          crop
        )

      return

    if self.state == GameState.SHINY_FOUND:
      print("WOOOHOOO SHINY FOUND!!!")
      return
