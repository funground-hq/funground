// line_link: the Uno talks to a computer in plain text lines, one command per line.
// Text lines at 115200 baud, so a funground sketch can talk to it in Play or on a computer
// (the board lessons, docs/lessons/board).
//
//   computer sends     Uno does                          Uno replies
//   HELLO              nothing                           UNO line_link 1
//   LED 1 / LED 0      built-in "L" light on / off       OK LED 1
//   READ 2             reads digital pin 2 (2..12)       PIN 2 1      (1 = HIGH)
//   READ A0            reads analogue pin A0 (A0..A5)    A0 512       (0..1023)
//   anything else      nothing                           ERR <the line>
//
// It also keeps the wire tester's job: a wire from pin 2 to GND is reported by itself,
// as WIRE 1 (connected) or WIRE 0 (open), whenever it changes.

const long BAUD = 115200;
const int WIRE_PIN = 2;
const int LINE_MAX = 32;

char line[LINE_MAX];
int lineLength = 0;
int lastWire;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(WIRE_PIN, INPUT_PULLUP);       // reads HIGH unless a wire pulls it to GND
  Serial.begin(BAUD);
  Serial.println("READY uno line_link 1");
  lastWire = digitalRead(WIRE_PIN);
  reportWire(lastWire);
}

void loop() {
  readCommands();
  watchWire();
}

// Collect characters until the end of a line, then act on the whole line.
void readCommands() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\r') continue;             // Windows line ends send \r\n
    if (c == '\n') {
      line[lineLength] = '\0';
      if (lineLength > 0) runCommand(line);
      lineLength = 0;
    } else if (lineLength < LINE_MAX - 1) {
      line[lineLength++] = toupper(c);   // "led 1" works as well as "LED 1"
    }
  }
}

void runCommand(const char *cmd) {
  if (strcmp(cmd, "HELLO") == 0) {
    Serial.println("UNO line_link 1");
  } else if (strcmp(cmd, "LED 1") == 0 || strcmp(cmd, "LED 0") == 0) {
    digitalWrite(LED_BUILTIN, cmd[4] == '1' ? HIGH : LOW);
    Serial.print("OK ");
    Serial.println(cmd);
  } else if (strncmp(cmd, "READ A", 6) == 0 && cmd[6] >= '0' && cmd[6] <= '5' && cmd[7] == '\0') {
    int n = cmd[6] - '0';
    Serial.print('A');
    Serial.print(n);
    Serial.print(' ');
    Serial.println(analogRead(A0 + n));
  } else if (strncmp(cmd, "READ ", 5) == 0 && isDigitalPin(cmd + 5)) {
    int pin = atoi(cmd + 5);
    if (pin != WIRE_PIN) pinMode(pin, INPUT_PULLUP);
    Serial.print("PIN ");
    Serial.print(pin);
    Serial.print(' ');
    Serial.println(digitalRead(pin) == HIGH ? 1 : 0);
  } else {
    Serial.print("ERR ");
    Serial.println(cmd);
  }
}

// Pins 2 to 12 only: 0 and 1 carry the USB serial line, 13 is the "L" light.
bool isDigitalPin(const char *s) {
  for (const char *p = s; *p; p++) if (!isdigit(*p)) return false;
  int pin = atoi(s);
  return *s != '\0' && pin >= 2 && pin <= 12;
}

void watchWire() {
  int state = digitalRead(WIRE_PIN);
  if (state != lastWire) {
    delay(20);                           // let the contact settle before believing it
    if (digitalRead(WIRE_PIN) == state) {
      lastWire = state;
      reportWire(state);
    }
  }
}

void reportWire(int state) {
  Serial.println(state == LOW ? "WIRE 1" : "WIRE 0");
}
