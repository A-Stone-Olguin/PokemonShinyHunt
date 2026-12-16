from datetime import datetime
from enum import Enum, auto
from pathlib import Path
import time

import numpy as np

from shiny_hunt.controllers.controller import Controller
from shiny_hunt.state_detector.state_machine import StateMachine


class WormholeState(Enum):
  UNKNOWN = auto()
  RESETTING = auto()
  PROFILE_SELECT = auto()
  OVERWORLD = auto()
  POKEMON = auto()
  SHINY_FOUND = auto()
  STUCK = auto()


class WormholeStateMachine(StateMachine):
  REGIONS_PATH = Path("./config/wormhole.json")
  TEMPLATE_DIR = Path("./debug/wormhole")

  def __init__(self, controller: Controller):
    super().__init__(controller, WormholeState.UNKNOWN)
    self.overworld_set = 0

  def determine_state(self, observations: dict[str, bool]) -> WormholeState:
    if (
        self.state == WormholeState.OVERWORLD
        and observations.get("profile", False)
        and time.monotonic() - self.overworld_set >= 15
    ):
      return WormholeState.STUCK

    # If we have been in overworld for over a minute, we have found the shiny probably
    if self.state == WormholeState.OVERWORLD and time.monotonic() - self.overworld_set >= 60:
      return WormholeState.SHINY_FOUND

    if (
        self.state in (WormholeState.UNKNOWN, WormholeState.RESETTING)
        and observations.get("profile", False)
    ):
      return WormholeState.PROFILE_SELECT

    if self.state == WormholeState.OVERWORLD and observations.get("pokemon", False):
      return WormholeState.POKEMON

    return self.state

  def run_state_action(self, frame: np.ndarray):
    now = time.monotonic()
    log_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if self.state == WormholeState.PROFILE_SELECT:
      if now - self.last_action_time >= 3:
        self.state = WormholeState.OVERWORLD
        print(log_time, "PUSH A")
        self.controller.press_a()
        self.last_action_time = now
        self.overworld_set = now
        self.pokemon_crops.clear()
      return

    if self.state == WormholeState.OVERWORLD:
      if 10 <= now - self.overworld_set <= 15:
        self.capture_pokemon(frame)
      return

    if self.state == WormholeState.RESETTING:
      if now - self.last_action_time >= 9:
        print(log_time, "RESET PUSH A")
        self.controller.press_a()
        self.last_action_time = now
      return

    if self.state == WormholeState.POKEMON:
      if now - self.last_action_time >= 3:
        print(log_time, "FOUND MATCH, RESETTING")
        self.state = WormholeState.RESETTING
        self.controller.press_start()
        self.last_action_time = now
        self.on_reset(frame)
      return

    if self.state == WormholeState.SHINY_FOUND:
      self.on_shiny()
      return

    if self.state == WormholeState.STUCK:
      self.on_stuck(f"{log_time} STUCK ON PROFILE SELECT, PUSH A MISSED")
