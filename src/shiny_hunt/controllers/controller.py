from abc import ABC, abstractmethod


class Controller(ABC):
  @abstractmethod
  def press(self, button: str):
    ...

  @abstractmethod
  def stick(self, direction: str):
    ...

  @abstractmethod
  def release(self, button: str):
    ...

  def press_a(self):
    self.press("A")

  def press_b(self):
    self.press("B")

  def press_start(self):
    self.press("START")

  def stick_up(self):
    self.stick("UP")

  def stick_release(self):
    self.stick("RELEASE")

  #### FOR D-PAD
  def press_up(self):
    self.press("UP")

  def press_down(self):
    self.press("DOWN")

  def press_left(self):
    self.press("LEFT")

  def press_right(self):
    self.press("RIGHT")
