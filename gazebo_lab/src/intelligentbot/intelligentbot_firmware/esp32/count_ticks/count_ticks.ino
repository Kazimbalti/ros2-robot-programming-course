// Turn one wheel exactly 10 times by hand and read the number.
// Ticks per turn = number / 10. Put it in intelligentbot_esp32.ino.
const int PIN_A = 17, PIN_B = 16;          // left wheel (right wheel: 23 and 22)
volatile long ticks = 0;

void IRAM_ATTR onTick() { ticks += digitalRead(PIN_B) ? 1 : -1; }

void setup() {
  Serial.begin(115200);
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_A), onTick, RISING);
}

void loop() {
  Serial.println(ticks);
  delay(200);
}
