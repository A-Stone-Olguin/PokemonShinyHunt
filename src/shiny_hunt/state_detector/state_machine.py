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
  STUCK = auto()


class StateMachine:
  def __init__(self, controller: ArduinoController, rm: RegionManager):
    self.state = GameState.UNKNOWN
    self.controller = controller
    self.last_action_time = 0
    self.overworld_set = 0
    self.pokemon_crops = []
    self.last_capture_time = 0
    self.region_manager = rm

  def run(self, observations: dict[str, bool], frame):
    new_state = self.determine_state(observations)

    if new_state != self.state:
      self.state = new_state

    self.run_state_action(frame)
    return self.state

  def determine_state(self, observations: dict[str, bool]) -> GameState:
    if (
        self.state == GameState.OVERWORLD
        and observations.get("profile", False)
        and time.monotonic() - self.overworld_set >= 15
    ):
      return GameState.STUCK

    # If we have been in overworld for over a minute, we have found the shiny probably
    if self.state == GameState.OVERWORLD and time.monotonic() - self.overworld_set >= 60:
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
        self.overworld_set = now
        self.pokemon_crops.clear()
      return

    if self.state == GameState.OVERWORLD:
      elapsed = now - self.overworld_set
      if 10 <= elapsed <= 25 and now - self.last_capture_time >= 1:
        self.last_capture_time = now
        region = self.region_manager.get("pokemon")
        if region is not None:
          self.pokemon_crops.append(region.crop(frame).copy())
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
      timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
      output_dir = Path("./debug/shiny") / timestamp
      output_dir.mkdir(parents=True, exist_ok=True)
      for i, pokemon_crop in enumerate(self.pokemon_crops):
        cv2.imwrite(
          str(output_dir / f"{i:02d}.png"),
          pokemon_crop
        )
      return

    if self.state == GameState.STUCK:
      print(logTime, "STUCK ON PROFILE SELECT, PUSH A MISSED")
      return
