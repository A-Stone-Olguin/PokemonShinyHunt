import time
import cv2
from cv2.typing import MatLike, Point

class FPS:
  def __init__(self, name: str):
    self.name = name
    self.fps = 0.0
    self.fps_start = time.perf_counter()
    self.frame_count = 0
    self.print_options = {
      "fontFace": cv2.FONT_HERSHEY_SIMPLEX,
      "fontScale": 0.7,
      "color": (255, 255, 255),
      "thickness": 2,
    }

  def write(self, frame: MatLike, coords: Point):
    cv2.putText(
      frame,
      f"{self.name} FPS: {self.fps:.1f}",
      coords,
      **self.print_options,
    )

  def compute(self):
      self.frame_count += 1
      elapsed = time.perf_counter() - self.fps_start
      if elapsed >= 1.0:
        self.fps = self.frame_count / elapsed
        self.frame_count = 0
        self.fps_start = time.perf_counter()
    