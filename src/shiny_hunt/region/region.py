from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import cv2
import json

# Crops are shrunk before comparing: ~4x less work and less camera noise.
SCALE = 0.5
# Hue x saturation bins. Coarse enough to absorb camera color drift, fine
# enough to separate a shiny palette from the normal one.
HIST_BINS = [18, 8]
HIST_RANGES = [0, 180, 0, 256]

@dataclass
class Region:
  name: str
  x: int
  y: int
  width: int
  height: int
  color: tuple = tuple([0, 255, 0]) #green
  threshold: float = 0.0
  hist_threshold: float = 0.22
  quorum: int = 3
  window: int = 5
  template: np.ndarray | None = field(default=None, repr=False) # The reference template
  _small_template: np.ndarray | None = field(default=None, init=False, repr=False)
  _template_hist: np.ndarray | None = field(default=None, init=False, repr=False)
  _votes: deque = field(init=False, repr=False)

  def __post_init__(self):
    self._votes = deque(maxlen=self.window)
    self.add_template(self.template)

  def crop(self, frame: np.ndarray) -> np.ndarray:
    return frame[
      self.y:self.y + self.height,
      self.x:self.x + self.width
    ]

  def draw(
    self,
    frame: np.ndarray,
    label: bool = True,
    selected: bool = False,
  ) -> None:
    thickness = 3 if selected else 2
    cv2.rectangle(
      frame,
      (self.x, self.y),
      (self.x + self.width, self.y + self.height),
      self.color,
      thickness,
    )

    if label:
      cv2.putText(
        frame,
        self.name,
        (self.x, self.y-8),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        self.color,
        thickness,
      )

  def add_template(self, template: np.ndarray | None):
    self.template = template
    self._votes.clear()
    if template is None:
      self._small_template = None
      self._template_hist = None
      return

    self._small_template, self._template_hist = self._prepare(template)

  def _prepare(self, image: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    small = cv2.resize(image, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, HIST_BINS, HIST_RANGES)
    return small, hist

  def matches(self, frame: np.ndarray) -> bool:
    if self.template is None:
      return False

    small, hist = self._prepare(self.crop(frame))
    distance = cv2.compareHist(self._template_hist, hist, cv2.HISTCMP_BHATTACHARYYA)
    matched = distance <= self.hist_threshold
    log = f"Region: {self.name}, Histogram distance: {distance:.3f}"

    # Correlation is the expensive check, so only run it when needed.
    if matched and self.threshold > 0:
      score = cv2.matchTemplate(small, self._small_template, cv2.TM_CCOEFF_NORMED)[0][0]
      matched = score >= self.threshold
      log += f", Correlation: {score:.3f}"

    self._votes.append(matched)
    votes = sum(self._votes)
    if matched:
      print(f"{log}, Votes: {votes}/{self.window}")

    return votes >= self.quorum

class RegionManager:
  def __init__(self, config_path: Path, template_dir: Path):
    self.config_path = config_path
    self.template_dir = template_dir
    self.regions: dict[str, Region] = {}

  def add(self, region: Region):
    self.regions[region.name] = region

  def get(self, name: str) -> Region | None:
    try:
      return self.regions[name]
    except KeyError:
      print("Region name not found")
      return None

  def draw(self, frame: np.ndarray, selected: str | None = None):
    for i, region in enumerate(self.regions.values()):
      region.draw(frame, selected=(region.name == selected))

      cv2.putText(
        frame,
        str(i),
        (region.x, region.y + region.height + 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        region.color,
        2
      )

  def save(self):
    data = {
      name: {
        "x": region.x,
        "y": region.y,
        "width": region.width,
        "height": region.height,
        "threshold": region.threshold,
        "hist_threshold": region.hist_threshold,
        "quorum": region.quorum,
        "window": region.window,
      }
      for name, region in self.regions.items()
    }
    with open(self.config_path, "w") as f:
      json.dump(data, f, indent=2)

  def load(self):
    with open(self.config_path, "r") as f:
      data = json.load(f)

    for name, values in data.items():
      try:
        template = cv2.imread(str(self.template_dir / f"{name}.png"), cv2.IMREAD_COLOR)
      except:
        template = None
      self.add(
        Region(
          name=name,
          template=template,
          **values,
        )
      )

  def remove(self, name: str):
    if name in self.regions:
      del self.regions[name]

  def detect(self, frame: np.ndarray):
    return {name: region.matches(frame) for name, region in self.regions.items()}

  def add_template(self, name: str, template: np.ndarray):
    if name in self.regions:
      self.regions[name].add_template(template)
