from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from pathlib import Path

import cv2
import numpy as np

from shiny_hunt.controllers.controller import Controller
from shiny_hunt.region.region import RegionManager


class StateMachine(ABC):
  RESETS_DIR = Path("./debug/resets")
  SHINY_DIR = Path("./debug/shiny")
  REGIONS_PATH: Path
  TEMPLATE_DIR: Path

  def __init__(self, controller: Controller, initial_state: Enum):
    self.controller = controller
    self.region_manager = RegionManager(self.REGIONS_PATH, self.TEMPLATE_DIR)
    self.state = initial_state
    self.last_action_time = 0
    self.resets = 0
    self.pokemon_crops = []
    self.finished = False

  def run(self, frame: np.ndarray) -> Enum:
    self.state = self.determine_state(self.region_manager.detect(frame))
    self.run_state_action(frame)
    return self.state

  @abstractmethod
  def determine_state(self, observations: dict[str, bool]) -> Enum:
    ...

  @abstractmethod
  def run_state_action(self, frame: np.ndarray):
    ...

  def capture_pokemon(self, frame: np.ndarray):
    region = self.region_manager.get("pokemon")
    if region is not None:
      self.pokemon_crops.append(region.crop(frame).copy())

  def on_reset(self, frame: np.ndarray):
    self.resets += 1
    print(f"RESET #### {self.resets}")
    region = self.region_manager.get("pokemon")
    if region is None:
      return
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    cv2.imwrite(str(self.RESETS_DIR / f"{timestamp}.png"), region.crop(frame))

  def on_shiny(self):
    print(f"WOOOHOOO SHINY FOUND after {self.resets} resets!!!")
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_dir = self.SHINY_DIR / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)
    for i, pokemon_crop in enumerate(self.pokemon_crops):
      cv2.imwrite(str(output_dir / f"{i:03d}.png"), pokemon_crop)
    self.finished = True

  def on_stuck(self, reason: str):
    print(f"{reason} after {self.resets} resets")
    self.finished = True
