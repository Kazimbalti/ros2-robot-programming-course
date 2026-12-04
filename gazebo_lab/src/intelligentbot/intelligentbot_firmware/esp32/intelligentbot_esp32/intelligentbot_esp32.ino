// IntelligentBot motor controller (ESP32 + L298N + 2 encoder motors)
//   from the Pi:  "left right\n"                        wanted speeds, rad/s
//   to the Pi:    "posL posR velL velR\n"  50 x a second  measured, rad and rad/s

const float TICKS_PER_TURN = 370;          // measure yours with count_ticks.ino
const float KP = 8.0, KI = 40.0, KFF = 11.0;
const unsigned long STEP_MS = 20, TIMEOUT_MS = 500;

struct Wheel {
  int pwm, in1, in2, encA, encB, sign;     // sign: which way is forward for the encoder
  volatile long ticks;
  long last;
  float target, speed, sum;
};
Wheel L = {15, 2, 4, 17, 16, 1, 0, 0, 0, 0, 0};
Wheel R = {19, 5, 18, 23, 22, -1, 0, 0, 0, 0, 0};

void IRAM_ATTR onLeft()  { L.ticks += digitalRead(L.encB) ? L.sign : -L.sign; }
void IRAM_ATTR onRight() { R.ticks += digitalRead(R.encB) ? R.sign : -R.sign; }

void start(Wheel &w, void (*isr)()) {
  pinMode(w.pwm, OUTPUT); pinMode(w.in1, OUTPUT); pinMode(w.in2, OUTPUT);
  pinMode(w.encA, INPUT_PULLUP); pinMode(w.encB, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(w.encA), isr, RISING);
}

float radians_of(long ticks) { return ticks * TWO_PI / TICKS_PER_TURN; }

void control(Wheel &w, float dt) {
  long now = w.ticks;
  float measured = radians_of(now - w.last) / dt;
  w.last = now;
  w.speed += 0.4 * (measured - w.speed);               // smooth the few ticks we get each step
  float error = w.target - w.speed;
  w.sum = constrain(w.sum + error * dt, -3.0, 3.0);
  float out = KFF * w.target + KP * error + KI * w.sum;
  if (w.target == 0) { out = 0; w.sum = 0; }
  digitalWrite(w.in1, out > 0);
  digitalWrite(w.in2, out < 0);
  analogWrite(w.pwm, constrain(fabs(out), 0, 255));
}

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(5);
  start(L, onLeft);
  start(R, onRight);
}

void loop() {
  static unsigned long lastStep = 0, lastCommand = 0;
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    float l, r;
    if (sscanf(line.c_str(), "%f %f", &l, &r) == 2) {
      L.target = l; R.target = r;
      lastCommand = millis();
    }
  }
  if (millis() - lastCommand > TIMEOUT_MS) L.target = R.target = 0;   // Pi is silent: stop
  if (millis() - lastStep >= STEP_MS) {
    float dt = (millis() - lastStep) / 1000.0;
    lastStep = millis();
    control(L, dt);
    control(R, dt);
    Serial.printf("%.3f %.3f %.2f %.2f\n", radians_of(L.last), radians_of(R.last), L.speed, R.speed);
  }
}
