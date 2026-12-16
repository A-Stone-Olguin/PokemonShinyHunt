from shiny_hunt.camera.camera import Camera
from shiny_hunt.debug.detector_debugger import DetectorDebugger
from shiny_hunt.controllers.arduino import ArduinoController, ArduinoConnector
from shiny_hunt.state_detector.wormhole import WormholeStateMachine
import cv2
import time

def main():
  cv2.setNumThreads(1)

  # camera = Camera("3DS", "./calibration.json")
  # camera.open()



  camera = Camera("3DS", "./calibration.json")
  camera.start()
  # camera.open()
  state_machine = WormholeStateMachine(ArduinoController(ArduinoConnector("/dev/ttyACM0")))
  debugger = DetectorDebugger(camera, state_machine)
  debugger.open()
  camera.stop()




  
  # arduino = ArduinoController(ArduinoConnector("/dev/ttyACM0"))
  # flip = True

  # while True:
  #   arduino.press_start()

  #   time.sleep(.5)
  #   arduino.press_a()

  #   time.sleep(.5)

  #   if flip:
  #     arduino.stick_up()
  #   else:
  #     arduino.stick_release()
  #   time.sleep(.5)

  #   flip = not flip
    


if __name__ == "__main__":
  main()