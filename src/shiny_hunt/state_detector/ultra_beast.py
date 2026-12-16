from datetime import datetime
from enum import Enum, auto
from pathlib import Path
import time

import numpy as np

from shiny_hunt.controllers.controller import Controller
from shiny_hunt.state_detector.state_machine import StateMachine


class UltraBeastState(Enum):
  UNKNOWN = auto()
  RESETTING = auto()
  PROFILE_SELECT = auto()
  OVERWORLD = auto()
  ENCOUNTER = auto()
  POKEMON = auto()
  SHINY_FOUND = auto()
  STUCK_PROFILE = auto()
  STUCK_OVERWORLD = auto()


class UltraBeastStateMachine(StateMachine):
  REGIONS_PATH = Path("./config/ultra_beast.json")
  TEMPLATE_DIR = Path("./debug/ultra_beast")

  def __init__(self, controller: Controller):
    super().__init__(controller, UltraBeastState.UNKNOWN)
    self.profile_set = 0
    self.encounter_set = 0

  def determine_state(self, observations: dict[str, bool]) -> UltraBeastState:
    now = time.monotonic()
    if (
        self.state == UltraBeastState.PROFILE_SELECT
        and observations.get("profile", False)
        and now - self.profile_set >= 15
    ):
      return UltraBeastState.STUCK_PROFILE

    if (
        self.state == UltraBeastState.ENCOUNTER
        and observations.get("overworld", False)
        and now - self.encounter_set >= 10
    ):
      return UltraBeastState.STUCK_OVERWORLD

    if self.state == UltraBeastState.ENCOUNTER and now - self.encounter_set >= 60:
      return UltraBeastState.SHINY_FOUND

    if (
        self.state in (UltraBeastState.UNKNOWN, UltraBeastState.RESETTING)
        and observations.get("profile", False)
    ):
      self.profile_set = now
      return UltraBeastState.PROFILE_SELECT

    if self.state == UltraBeastState.PROFILE_SELECT and observations.get("overworld", False):
      return UltraBeastState.OVERWORLD

    if self.state == UltraBeastState.ENCOUNTER and observations.get("pokemon", False):
      return UltraBeastState.POKEMON

    return self.state

  def run_state_action(self, frame: np.ndarray):
    now = time.monotonic()
    log_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if self.state == UltraBeastState.PROFILE_SELECT:
      if self.last_action_time < self.profile_set and now - self.last_action_time >= 3:
        print(log_time, "PUSH A")
        self.controller.press_a()
        self.last_action_time = now
        self.pokemon_crops.clear()
      return

    if self.state == UltraBeastState.OVERWORLD:
      if now - self.last_action_time >= 3:
        print(log_time, "OVERWORLD PUSH A")
        self.state = UltraBeastState.ENCOUNTER
        self.controller.press_a()
        self.last_action_time = now
        self.encounter_set = now
      return

    if self.state == UltraBeastState.ENCOUNTER:
      if 10 <= now - self.encounter_set <= 15:
        self.capture_pokemon(frame)
      return

    if self.state == UltraBeastState.RESETTING:
      if now - self.last_action_time >= 9:
        print(log_time, "RESET PUSH A")
        self.controller.press_a()
        self.last_action_time = now
      return

    if self.state == UltraBeastState.POKEMON:
      if now - self.last_action_time >= 3:
        print(log_time, "FOUND MATCH, RESETTING")
        self.state = UltraBeastState.RESETTING
        self.controller.press_start()
        self.last_action_time = now
        self.on_reset(frame)
      return

    if self.state == UltraBeastState.SHINY_FOUND:
      self.on_shiny()
      return

    if self.state == UltraBeastState.STUCK_PROFILE:
      self.on_stuck(f"{log_time} STUCK ON PROFILE SELECT, PUSH A MISSED")
      return

    if self.state == UltraBeastState.STUCK_OVERWORLD:
      self.on_stuck(f"{log_time} STUCK IN OVERWORLD, PUSH A MISSED")
