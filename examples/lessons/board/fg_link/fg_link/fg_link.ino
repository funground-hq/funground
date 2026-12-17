// fg_link: one program for the Arduino Uno that most beginner projects can share.
// Load it once. After that, a Funground sketch (Python, in Play or on a computer) does
// the thinking, and the board does what needs exact timing: tones, servo pulses,
// stepping, measuring an echo, noticing a button press shorter than one frame.
//
// It speaks plain text lines at 115200 baud, one command per line. A learner can type
// the same commands into a serial monitor and watch the board answer.
// It keeps line_link 1's commands (HELLO, LED, READ) and its wire report (WIRE 1 / WIRE 0 when
// pin 2 is joined to GND or let go), so the board lessons still work. The wire report stops as
// soon as a command uses pin 2 for anything but READ, or after STOP.
//
//   command                      what the board does                     reply
//   HELLO                        nothing                                 UNO fg_link 2
//   CAPS                         nothing                                 CAPS DOUT DIN AIN PWM ...
//   LED 1 / LED 0                built-in "L" light on / off             OK LED 1
//   MODE 7 OUT | IN | PULLUP     sets pin 7                              OK MODE 7 OUT
//   WRITE 7 1                    pin 7 high (0 = low)                    OK WRITE 7 1
//   READ 2 / READ A0             reads once                              PIN 2 1 / A0 512
//   PWM 9 128                    dims: 0..255 on pins 3 5 6 9 10 11      OK PWM 9 128
//   TONE 8 440 [ms]              a note on pin 8 (until NOTONE if no ms) OK TONE 8 440
//   NOTONE 8                     silence                                 OK NOTONE 8
//   SERVO 9 90 / SERVO 9 OFF     servo to 90 degrees / let it go         OK SERVO 9 90
//   WATCH 2 [ms]                 reports pin 2 by itself when it changes PIN 2 0  (later, unasked)
//   WATCH A0 [step]              reports A0 when it moves by step        A0 530   (later, unasked)
//   UNWATCH 2 / UNWATCH A0       stops reporting                         OK UNWATCH 2
//   PULSE 7 6                    ultrasonic: trigger 7, echo 6           CM 7 23  (-1 = no echo)
//   SHIFT 4 3 2 170 [b2 ...]     bytes out to a 74HC595: data clock latch OK SHIFT 1
//   STEP 8 9 10 11 512 [ms]      stepper through a ULN2003; - reverses   OK STEP 512, then DONE STEP
//   DHT 5                        DHT11 temperature and humidity          DHT 5 24 61
//   I2C W 39 0 255               bytes to the I2C device at address 39   OK I2C W 39 2
//   I2C R 104 6 [59]             6 bytes from 104 (from register 59)     I2C 104 1 2 3 4 5 6
//   COUNT 2 ON | OFF | ?         counts pulses on pin 2 or 3             COUNT 2 117
//   STOP                         everything off, every watch stopped     OK STOP
//   anything else                nothing                                 ERR <the line> <why>
//
// Pins 0 and 1 carry the USB serial line, so they are refused.
// Two parts of the chip are shared, and the board says so instead of failing quietly:
// servos use Timer1, which also dims pins 9 and 10; tones use Timer2, which also dims 3 and 11.

#include <Arduino.h>
#include <Servo.h>
#include <Wire.h>

const long BAUD = 115200;
const int LINE_MAX = 64;
const int MAX_TOKENS = 12;
const int PIN_COUNT = 20;           // 0..13 digital, 14..19 are A0..A5
const int SERVO_SLOTS = 6;

char line[LINE_MAX];
int lineLength = 0;
bool lineTooLong = false;
char *tok[MAX_TOKENS];
int ntok = 0;

// Watching: a pin reports itself when it changes.
bool watched[PIN_COUNT];
int watchArg[PIN_COUNT];            // digital: settle time in ms; analogue: smallest step
int lastValue[PIN_COUNT];
int candidate[PIN_COUNT];
unsigned long changedAt[PIN_COUNT];
unsigned long lastAnalogCheck = 0;

// Servos: up to six, each on its own pin.
Servo servos[SERVO_SLOTS];
int servoPin[SERVO_SLOTS] = {-1, -1, -1, -1, -1, -1};
int servoCount() { int n = 0; for (int i = 0; i < SERVO_SLOTS; i++) if (servoPin[i] >= 0) n++; return n; }

// Tone: one at a time (the chip has one tone timer).
int tonePin = -1;
unsigned long toneEnds = 0;

// Stepping runs a little at a time, so the board keeps listening while a motor turns.
int stepPins[4];
long stepsLeft = 0;
int stepDir = 1;
int stepPhase = 0;
unsigned long stepEvery = 2;
unsigned long lastStepAt = 0;
const byte HALF_STEP[8] = {0b1000, 0b1100, 0b0100, 0b0110, 0b0010, 0b0011, 0b0001, 0b1001};

// line_link 1's wire report on pin 2, kept for the board lessons.
const int WIRE_PIN = 2;
bool wireReport = true;
int lastWire;

// Counting on the two pins that can interrupt.
volatile unsigned long counts[2];
bool counting[2];
void countPin2() { counts[0]++; }
void countPin3() { counts[1]++; }

// ---------- small helpers ----------

void reply(const __FlashStringHelper *what) { Serial.println(what); }

void err(const __FlashStringHelper *why) {
  Serial.print(F("ERR "));
  for (int i = 0; i < ntok; i++) { if (i) Serial.print(' '); Serial.print(tok[i]); }
  Serial.print(' ');
  Serial.println(why);
}

void okEcho() {                       // "OK" followed by the command as it was understood
  Serial.print(F("OK"));
  for (int i = 0; i < ntok; i++) { Serial.print(' '); Serial.print(tok[i]); }
  Serial.println();
}

bool isNumber(const char *s) {
  if (*s == '-') s++;
  if (!*s) return false;
  for (; *s; s++) if (!isdigit(*s)) return false;
  return true;
}

// "7" -> 7, "A0" -> 14. Returns -1 for anything else.
int pinOf(const char *s) {
  if (s[0] == 'A' && s[1] >= '0' && s[1] <= '5' && s[2] == '\0') return 14 + (s[1] - '0');
  if (!isNumber(s)) return -1;
  int p = atoi(s);
  return (p >= 0 && p <= 19) ? p : -1;
}

bool isAnalog(int pin) { return pin >= 14; }
bool isPwmPin(int pin) { return pin == 3 || pin == 5 || pin == 6 || pin == 9 || pin == 10 || pin == 11; }

// Checks a pin argument and explains the refusal. Returns -1 after replying with ERR.
int usablePin(const char *s) {
  int p = pinOf(s);
  if (p < 0) { err(F("no such pin (0..13 or A0..A5)")); return -1; }
  if (p <= 1) { err(F("pins 0 and 1 carry the USB serial line")); return -1; }
  if (p == WIRE_PIN && strcmp(tok[0], "READ")) wireReport = false;   // pin 2 has a new job
  return p;
}

bool needArgs(int n) {
  if (ntok - 1 < n) { err(F("needs more numbers")); return false; }
  return true;
}

int servoIndex(int pin) { for (int i = 0; i < SERVO_SLOTS; i++) if (servoPin[i] == pin) return i; return -1; }

void reportPin(int pin, int value) {
  if (isAnalog(pin)) { Serial.print('A'); Serial.print(pin - 14); }
  else { Serial.print(F("PIN ")); Serial.print(pin); }
  Serial.print(' ');
  Serial.println(value);
}

int readPin(int pin) { return isAnalog(pin) ? analogRead(pin) : (digitalRead(pin) == HIGH ? 1 : 0); }

// ---------- commands ----------

void cmdMode() {
  if (!needArgs(2)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  if (!strcmp(tok[2], "OUT")) pinMode(p, OUTPUT);
  else if (!strcmp(tok[2], "IN")) pinMode(p, INPUT);
  else if (!strcmp(tok[2], "PULLUP")) pinMode(p, INPUT_PULLUP);
  else { err(F("mode is OUT, IN or PULLUP")); return; }
  okEcho();
}

void cmdWrite() {
  if (!needArgs(2)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  if (strcmp(tok[2], "0") && strcmp(tok[2], "1")) { err(F("value is 0 or 1")); return; }
  if (servoIndex(p) >= 0) { err(F("pin is a servo; SERVO pin OFF first")); return; }
  pinMode(p, OUTPUT);
  digitalWrite(p, tok[2][0] == '1' ? HIGH : LOW);
  okEcho();
}

void cmdRead() {
  if (!needArgs(1)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  if (!isAnalog(p) && p != LED_BUILTIN && p != WIRE_PIN && !watched[p]) pinMode(p, INPUT_PULLUP);  // line_link 1 did the same
  reportPin(p, readPin(p));
}

void cmdPwm() {
  if (!needArgs(2)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  if (!isPwmPin(p)) { err(F("dims only on pins 3 5 6 9 10 11")); return; }
  if ((p == 9 || p == 10) && servoCount() > 0) { err(F("pins 9 and 10 cannot dim while a servo runs (Timer1)")); return; }
  if ((p == 3 || p == 11) && tonePin >= 0) { err(F("pins 3 and 11 cannot dim while a tone plays (Timer2)")); return; }
  if (!isNumber(tok[2])) { err(F("value is 0..255")); return; }
  int v = constrain(atoi(tok[2]), 0, 255);
  pinMode(p, OUTPUT);
  analogWrite(p, v);
  okEcho();
}

void cmdTone() {
  if (!needArgs(2)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  if (!isNumber(tok[2]) || atol(tok[2]) < 31 || atol(tok[2]) > 20000) { err(F("frequency is 31..20000 Hz")); return; }
  if (tonePin >= 0 && tonePin != p) noTone(tonePin);
  tonePin = p;
  if (ntok > 3 && isNumber(tok[3])) { tone(p, atoi(tok[2]), atol(tok[3])); toneEnds = millis() + atol(tok[3]); }
  else { tone(p, atoi(tok[2])); toneEnds = 0; }
  okEcho();
}

void cmdNoTone() {
  if (!needArgs(1)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  noTone(p);
  if (p == tonePin) tonePin = -1;
  okEcho();
}

void cmdServo() {
  if (!needArgs(2)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  int i = servoIndex(p);
  if (!strcmp(tok[2], "OFF")) {
    if (i >= 0) { servos[i].detach(); servoPin[i] = -1; }
    okEcho();
    return;
  }
  if (!isNumber(tok[2])) { err(F("angle is 0..180 or OFF")); return; }
  if (i < 0) {
    for (int k = 0; k < SERVO_SLOTS; k++) if (servoPin[k] < 0) { i = k; break; }
    if (i < 0) { err(F("six servos at most")); return; }
    servos[i].attach(p);
    servoPin[i] = p;
  }
  servos[i].write(constrain(atoi(tok[2]), 0, 180));
  okEcho();
}

void cmdWatch(bool on) {
  if (!needArgs(1)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  watched[p] = on;
  if (on) {
    int dflt = isAnalog(p) ? 8 : 20;
    watchArg[p] = (ntok > 2 && isNumber(tok[2])) ? max(1, atoi(tok[2])) : dflt;
    if (!isAnalog(p) && p != LED_BUILTIN) pinMode(p, INPUT_PULLUP);
    lastValue[p] = candidate[p] = readPin(p);
    changedAt[p] = millis();
    okEcho();
    reportPin(p, lastValue[p]);       // the starting value, so the sketch is never guessing
  } else okEcho();
}

void cmdPulse() {
  if (!needArgs(2)) return;
  int trig = usablePin(tok[1]); if (trig < 0) return;
  int echo = usablePin(tok[2]); if (echo < 0) return;
  pinMode(trig, OUTPUT);
  pinMode(echo, INPUT);
  digitalWrite(trig, LOW); delayMicroseconds(2);
  digitalWrite(trig, HIGH); delayMicroseconds(10);
  digitalWrite(trig, LOW);
  unsigned long us = pulseIn(echo, HIGH, 25000UL);   // about 4 m and back
  Serial.print(F("CM ")); Serial.print(trig); Serial.print(' ');
  Serial.println(us == 0 ? -1L : (long)(us / 58));
}

void cmdShift() {
  if (!needArgs(4)) return;
  int d = usablePin(tok[1]); if (d < 0) return;
  int c = usablePin(tok[2]); if (c < 0) return;
  int l = usablePin(tok[3]); if (l < 0) return;
  pinMode(d, OUTPUT); pinMode(c, OUTPUT); pinMode(l, OUTPUT);
  digitalWrite(l, LOW);
  int n = 0;
  for (int i = 4; i < ntok; i++) {
    if (!isNumber(tok[i])) continue;
    shiftOut(d, c, MSBFIRST, (byte)constrain(atoi(tok[i]), 0, 255));
    n++;
  }
  digitalWrite(l, HIGH);
  Serial.print(F("OK SHIFT ")); Serial.println(n);
}

void cmdStep() {
  if (!needArgs(5)) return;
  for (int i = 0; i < 4; i++) { stepPins[i] = usablePin(tok[1 + i]); if (stepPins[i] < 0) return; pinMode(stepPins[i], OUTPUT); }
  if (!isNumber(tok[5])) { err(F("steps is a whole number, negative to reverse")); return; }
  long n = atol(tok[5]);
  stepDir = n < 0 ? -1 : 1;
  stepsLeft = labs(n);
  stepEvery = (ntok > 6 && isNumber(tok[6])) ? max(1, atoi(tok[6])) : 2;
  lastStepAt = millis();
  Serial.print(F("OK STEP ")); Serial.println(n);
}

void stepTick() {
  if (stepsLeft <= 0 || millis() - lastStepAt < stepEvery) return;
  lastStepAt = millis();
  stepPhase = (stepPhase + stepDir + 8) % 8;
  for (int i = 0; i < 4; i++) digitalWrite(stepPins[i], (HALF_STEP[stepPhase] >> (3 - i)) & 1);
  if (--stepsLeft == 0) {
    for (int i = 0; i < 4; i++) digitalWrite(stepPins[i], LOW);   // coils off: cooler, quieter
    reply(F("DONE STEP"));
  }
}

// DHT11: the sensor answers a start pulse with 40 bits, each bit's length saying 0 or 1.
// The board must time these to microseconds, which a sketch over USB never could.
bool readDht11(int pin, int &temp, int &hum) {
  byte data[5] = {0, 0, 0, 0, 0};
  pinMode(pin, OUTPUT); digitalWrite(pin, LOW); delay(20);
  digitalWrite(pin, HIGH); delayMicroseconds(30);
  pinMode(pin, INPUT_PULLUP);
  if (pulseIn(pin, LOW, 200) == 0) return false;      // sensor's "I'm here"
  for (int i = 0; i < 40; i++) {
    unsigned long high = pulseIn(pin, HIGH, 200);
    if (high == 0) return false;
    data[i / 8] <<= 1;
    if (high > 40) data[i / 8] |= 1;
  }
  if ((byte)(data[0] + data[1] + data[2] + data[3]) != data[4]) return false;
  hum = data[0]; temp = data[2];
  return true;
}

void cmdDht() {
  if (!needArgs(1)) return;
  int p = usablePin(tok[1]); if (p < 0) return;
  int t, h;
  if (!readDht11(p, t, h)) { err(F("no reply from a DHT11 on that pin")); return; }
  Serial.print(F("DHT ")); Serial.print(p); Serial.print(' '); Serial.print(t); Serial.print(' '); Serial.println(h);
}

void cmdI2c() {
  if (!needArgs(2)) return;
  if (!isNumber(tok[2])) { err(F("address is a number, e.g. 39")); return; }
  int addr = atoi(tok[2]);
  if (!strcmp(tok[1], "W")) {
    Wire.beginTransmission(addr);
    int n = 0;
    for (int i = 3; i < ntok; i++) if (isNumber(tok[i])) { Wire.write((byte)atoi(tok[i])); n++; }
    if (Wire.endTransmission() != 0) { err(F("no device answered at that address")); return; }
    Serial.print(F("OK I2C W ")); Serial.print(addr); Serial.print(' '); Serial.println(n);
  } else if (!strcmp(tok[1], "R")) {
    if (!needArgs(3) || !isNumber(tok[3])) return;
    int n = constrain(atoi(tok[3]), 1, 16);
    if (ntok > 4 && isNumber(tok[4])) {
      Wire.beginTransmission(addr); Wire.write((byte)atoi(tok[4]));
      if (Wire.endTransmission(false) != 0) { err(F("no device answered at that address")); return; }
    }
    if (Wire.requestFrom(addr, n) != n) { err(F("the device sent fewer bytes")); return; }
    Serial.print(F("I2C ")); Serial.print(addr);
    while (Wire.available()) { Serial.print(' '); Serial.print(Wire.read()); }
    Serial.println();
  } else err(F("I2C W or I2C R"));
}

void cmdCount() {
  if (!needArgs(2)) return;
  int p = pinOf(tok[1]);
  if (p == WIRE_PIN) wireReport = false;
  if (p != 2 && p != 3) { err(F("counts only on pins 2 and 3")); return; }
  int k = p - 2;
  if (!strcmp(tok[2], "ON")) {
    pinMode(p, INPUT_PULLUP);
    noInterrupts(); counts[k] = 0; interrupts();
    attachInterrupt(digitalPinToInterrupt(p), k ? countPin3 : countPin2, FALLING);
    counting[k] = true; okEcho();
  } else if (!strcmp(tok[2], "OFF")) {
    detachInterrupt(digitalPinToInterrupt(p)); counting[k] = false; okEcho();
  } else if (!strcmp(tok[2], "?")) {
    noInterrupts(); unsigned long c = counts[k]; interrupts();
    Serial.print(F("COUNT ")); Serial.print(p); Serial.print(' '); Serial.println(c);
  } else err(F("COUNT pin ON, OFF or ?"));
}

void cmdStop() {
  wireReport = false;
  for (int i = 0; i < SERVO_SLOTS; i++) if (servoPin[i] >= 0) { servos[i].detach(); servoPin[i] = -1; }
  if (tonePin >= 0) { noTone(tonePin); tonePin = -1; }
  for (int p = 0; p < PIN_COUNT; p++) watched[p] = false;
  if (stepsLeft > 0) { stepsLeft = 0; for (int i = 0; i < 4; i++) digitalWrite(stepPins[i], LOW); }
  for (int k = 0; k < 2; k++) if (counting[k]) { detachInterrupt(digitalPinToInterrupt(2 + k)); counting[k] = false; }
  for (int p = 2; p <= 13; p++) { digitalWrite(p, LOW); pinMode(p, INPUT); }
  reply(F("OK STOP"));
}

void runCommand() {
  const char *c = tok[0];
  if (!strcmp(c, "HELLO")) reply(F("UNO fg_link 2"));
  else if (!strcmp(c, "CAPS")) reply(F("CAPS DOUT DIN AIN PWM TONE SERVO WATCH PULSE SHIFT STEP DHT I2C COUNT"));
  else if (!strcmp(c, "LED") && ntok == 2 && (!strcmp(tok[1], "1") || !strcmp(tok[1], "0"))) {
    pinMode(LED_BUILTIN, OUTPUT);
    digitalWrite(LED_BUILTIN, tok[1][0] == '1' ? HIGH : LOW);
    okEcho();
  }
  else if (!strcmp(c, "MODE")) cmdMode();
  else if (!strcmp(c, "WRITE")) cmdWrite();
  else if (!strcmp(c, "READ")) cmdRead();
  else if (!strcmp(c, "PWM")) cmdPwm();
  else if (!strcmp(c, "TONE")) cmdTone();
  else if (!strcmp(c, "NOTONE")) cmdNoTone();
  else if (!strcmp(c, "SERVO")) cmdServo();
  else if (!strcmp(c, "WATCH")) cmdWatch(true);
  else if (!strcmp(c, "UNWATCH")) cmdWatch(false);
  else if (!strcmp(c, "PULSE")) cmdPulse();
  else if (!strcmp(c, "SHIFT")) cmdShift();
  else if (!strcmp(c, "STEP")) cmdStep();
  else if (!strcmp(c, "DHT")) cmdDht();
  else if (!strcmp(c, "I2C")) cmdI2c();
  else if (!strcmp(c, "COUNT")) cmdCount();
  else if (!strcmp(c, "STOP")) cmdStop();
  else err(F("unknown command (try CAPS)"));
}

// ---------- reading lines ----------

void splitLine() {
  ntok = 0;
  char *p = line;
  while (*p && ntok < MAX_TOKENS) {
    while (*p == ' ' || *p == '\t') *p++ = '\0';
    if (!*p) break;
    tok[ntok++] = p;
    while (*p && *p != ' ' && *p != '\t') p++;
  }
}

void readCommands() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\r') continue;               // Windows line ends send \r\n
    if (c == '\n') {
      line[lineLength] = '\0';
      if (lineTooLong) { ntok = 0; err(F("line too long (63 characters at most)")); }
      else if (lineLength > 0) { splitLine(); if (ntok) runCommand(); }
      lineLength = 0; lineTooLong = false;
    } else if (lineLength < LINE_MAX - 1) {
      line[lineLength++] = toupper(c);     // "led 1" works as well as "LED 1"
    } else lineTooLong = true;
  }
}

void watchPins() {
  unsigned long now = millis();
  bool analogDue = now - lastAnalogCheck >= 20;     // analogue values at most 50 times a second
  if (analogDue) lastAnalogCheck = now;
  for (int p = 2; p < PIN_COUNT; p++) {
    if (!watched[p]) continue;
    if (isAnalog(p)) {
      if (!analogDue) continue;
      int v = analogRead(p);
      if (abs(v - lastValue[p]) >= watchArg[p]) { lastValue[p] = v; reportPin(p, v); }
    } else {
      int v = readPin(p);
      if (v != candidate[p]) { candidate[p] = v; changedAt[p] = now; }
      else if (v != lastValue[p] && now - changedAt[p] >= (unsigned long)watchArg[p]) { lastValue[p] = v; reportPin(p, v); }
    }
  }
}

void watchWire() {
  int state = digitalRead(WIRE_PIN);
  if (state == lastWire) return;
  delay(20);                               // let the contact settle before believing it
  if (digitalRead(WIRE_PIN) != state) return;
  lastWire = state;
  Serial.println(state == LOW ? F("WIRE 1") : F("WIRE 0"));
}

void setup() {
  Serial.begin(BAUD);
  Wire.begin();
  Wire.setWireTimeout(25000, true);       // a missing or stuck I2C device cannot freeze the board
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(WIRE_PIN, INPUT_PULLUP);         // reads HIGH unless a wire pulls it to GND
  Serial.println(F("READY uno fg_link 2"));
  lastWire = digitalRead(WIRE_PIN);
  Serial.println(lastWire == LOW ? F("WIRE 1") : F("WIRE 0"));
}

void loop() {
  readCommands();
  if (wireReport) watchWire();
  watchPins();
  stepTick();
  if (tonePin >= 0 && toneEnds && (long)(millis() - toneEnds) >= 0) { tonePin = -1; toneEnds = 0; }
}
