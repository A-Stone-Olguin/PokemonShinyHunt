#include <Servo.h>

Servo startServo;
Servo stickServo;
Servo aServo;

const int START_SERVO_PIN = 9;
const int STICK_SERVO_PIN = 10;
const int A_SERVO_PIN = 11;

const int START_REST_ANGLE = 90;
const int START_PUSH_ANGLE = 65;

const int STICK_REST_ANGLE = 90;
const int STICK_PUSH_ANGLE = 45;

const int A_REST_ANGLE = 135;
const int A_PUSH_ANGLE = 118;


void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);

  startServo.attach(START_SERVO_PIN);
  stickServo.attach(STICK_SERVO_PIN);
  aServo.attach(A_SERVO_PIN);
  
  startServo.write(START_REST_ANGLE);
  stickServo.write(STICK_REST_ANGLE);
  aServo.write(A_REST_ANGLE);

  Serial.println("READY");
}

void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    handleCommand(command);
  }
}

void handleCommand(String command) {
  if (command == "PRESS_START") {
    pressStart();
    return;
  }

  if (command == "PRESS_A") {
    pressA();
    return;
  }

  if (command == "STICK_UP") {
    stickUp();
    return;
  }

  if (command == "STICK_RELEASE") {
    stickRelease();
    return;
  }

  if (command == "PING") {
    Serial.println("PONG");
    return;
  }

  Serial.print("ERROR UNKOWN COMMAND ");
  Serial.println(command);
}

void pressStart() {
  // startServo.write(START_PUSH_ANGLE);
  // delay(150);
  // startServo.write(START_REST_ANGLE);


  for (int angle = START_REST_ANGLE; angle >= START_PUSH_ANGLE; angle--) {
    startServo.write(angle);
    delay(10);
  }
  startServo.write(START_REST_ANGLE);
  Serial.println("OK PRESS_START");
}

void pressA() {
  // aServo.write(A_PUSH_ANGLE);
  // delay(150);
  // aServo.write(A_REST_ANGLE);

  for (int angle = A_REST_ANGLE; angle >= A_PUSH_ANGLE; angle--) {
    aServo.write(angle);
    delay(10);
  }
  aServo.write(A_REST_ANGLE);
  Serial.println("OK PRESS_A");
}

void stickUp() {
  int currentAngle = stickServo.read();

  for (int angle = currentAngle; angle >= STICK_PUSH_ANGLE; angle--) {
    stickServo.write(angle);
    delay(10);
  }

  Serial.println("OK STICK_UP");
}

void stickRelease() {
  stickServo.write(STICK_REST_ANGLE);

  Serial.println("OK STICK_RELEASE");
}
