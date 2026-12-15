#include <Servo.h>

Servo valveServo;
const int PIN_PWM      = 9;
const int PIN_PRESSURE = A1;
const int PIN_DELTA_P  = A3;
const int PIN_FLOW     = 2;  // External interrupt INT0

const int ANGLE_MIN = 0;
const int ANGLE_MAX = 100;
const int STEP_DEG  = 2;
const int SAMPLES_PER_STEP = 10;

int  currentAngle  = 0;
bool isOpening     = true;
bool testStarted   = false;
bool testFinished  = false;

const float Vs = 5.0;
volatile int pulseCount = 0;
unsigned long prevTimeMs = 0;
int sampleCounter = 0;

void countPulse() {
  pulseCount++;
}

void setup() {
  Serial.begin(9600);

  pinMode(PIN_FLOW, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_FLOW), countPulse, FALLING);

  valveServo.attach(PIN_PWM);
  valveServo.write(ANGLE_MIN); // Start fully closed

  Serial.println("Time(ms),Pressure(kPa),DeltaP(kPa),Flow(L/min),Opening(deg)");
}

void loop() {
  // Wait for 'S' handshake trigger from Python DAQ script
  if (!testStarted) {
    if (Serial.available() > 0) {
      char cmd = Serial.read();
      if (cmd == 'S' || cmd == 's') {
        testStarted  = true;
        testFinished = false;
        isOpening    = true;
        currentAngle = ANGLE_MIN;
        sampleCounter = 0;

        valveServo.write(currentAngle);
        delay(2000); // Allow hydraulic line to settle

        noInterrupts();
        pulseCount = 0;
        interrupts();
        prevTimeMs = millis();
      }
    }
    return;
  }

  if (testFinished) {
    return;
  }

  // Acquire SAMPLES_PER_STEP readings at 100 ms intervals per angle
  if (sampleCounter < SAMPLES_PER_STEP) {
    valveServo.write(currentAngle);

    if ((millis() - prevTimeMs) >= 100) {
      unsigned long now = millis();

      // Atomic read-and-reset (< 1 us critical section)
      noInterrupts();
      int pulses = pulseCount;
      pulseCount = 0;
      interrupts();

      prevTimeMs = now;

      float frequency = pulses * 10.0;
      float flowLmin  = (frequency > 0.0) ? ((frequency + 4.0) / 360.0) : 0.0;

      float vPressure = analogRead(PIN_PRESSURE) * Vs / 1023.0;
      float vDeltaP   = analogRead(PIN_DELTA_P)  * Vs / 1023.0;

      // Transducer transfer function: Vout = Vs * (0.018 * P_kPa + 0.04)
      float pLine  = (vPressure / Vs - 0.04) / 0.018;
      float pDelta = (vDeltaP   / Vs - 0.04) / 0.018;

      Serial.print(now);          Serial.print(",");
      Serial.print(pLine, 2);     Serial.print(",");
      Serial.print(pDelta, 2);    Serial.print(",");
      Serial.print(flowLmin, 3);  Serial.print(",");
      Serial.println(currentAngle);

      sampleCounter++;
    }
  } else {
    // Advance angle after completing steady-state samples
    sampleCounter = 0;

    if (isOpening) {
      currentAngle += STEP_DEG;
      if (currentAngle >= ANGLE_MAX) {
        currentAngle = ANGLE_MAX;
        isOpening = false; // Switch to closing sweep for hysteresis analysis
      }
    } else {
      currentAngle -= STEP_DEG;
      if (currentAngle <= ANGLE_MIN) {
        currentAngle = ANGLE_MIN;
        valveServo.write(currentAngle);
        testFinished = true;
      }
    }
  }
}
