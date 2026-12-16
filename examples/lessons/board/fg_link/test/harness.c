// Runs fg_link's compiled program on an emulated ATmega328P (simavr), types commands into its
// serial port, moves input pins, sets analogue voltages, and checks what the board says back.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sim_avr.h"
#include "sim_elf.h"
#include "avr_uart.h"
#include "avr_ioport.h"
#include "avr_adc.h"

static avr_t *avr;
static char out[65536];
static int outLen = 0;
static int ledState = 0, pb5Changes = 0, pd4Changes = 0;
static int fails = 0, passes = 0;

static void uartOut(struct avr_irq_t *irq, uint32_t value, void *param) {
  if (outLen < (int)sizeof(out) - 1) { out[outLen++] = (char)value; out[outLen] = 0; }
}
static void ledHook(struct avr_irq_t *irq, uint32_t value, void *param) { ledState = value; pb5Changes++; }
static void pd4Hook(struct avr_irq_t *irq, uint32_t value, void *param) { pd4Changes++; }

static void runMs(double ms) {
  avr_cycle_count_t end = avr->cycle + (avr_cycle_count_t)(ms * 16000.0);
  while (avr->cycle < end) {
    int st = avr_run(avr);
    if (st == cpu_Done || st == cpu_Crashed) { printf("CPU stopped (%d)\n", st); exit(2); }
  }
}

static void send(const char *line) {
  avr_irq_t *in = avr_io_getirq(avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_INPUT);
  for (const char *p = line; *p; p++) { avr_raise_irq(in, (uint8_t)*p); runMs(0.2); }
  avr_raise_irq(in, '\n');
}

static void pin(char port, int bit, int level) {
  avr_raise_irq(avr_io_getirq(avr, AVR_IOCTL_IOPORT_GETIRQ(port), bit), level);
}
static void volts(int channel, int millivolts) {
  avr_raise_irq(avr_io_getirq(avr, AVR_IOCTL_ADC_GETIRQ, ADC_IRQ_ADC0 + channel), millivolts);
}

static int mark = 0;   // replies since the last check
static void expect(const char *what, const char *needle) {
  const char *since = out + mark;
  int ok = strstr(since, needle) != NULL;
  printf("%s  %-46s expects \"%s\"\n", ok ? "pass" : "FAIL", what, needle);
  if (!ok) { printf("      board said: %s\n", since); fails++; } else passes++;
}
static void step(const char *cmd, double ms, const char *needle) {
  mark = outLen; send(cmd); runMs(ms); expect(cmd, needle);
}
static void check(const char *what, int ok) {
  printf("%s  %s\n", ok ? "pass" : "FAIL", what); ok ? passes++ : fails++;
}

int main(int argc, char **argv) {
  elf_firmware_t f = {{0}};
  if (elf_read_firmware(argv[1], &f)) { printf("cannot read %s\n", argv[1]); return 2; }
  avr = avr_make_mcu_by_name("atmega328p");
  avr_init(avr);
  avr->frequency = 16000000;
  avr->aref = avr->avcc = avr->vcc = 5000;
  avr_load_firmware(avr, &f);

  uint32_t flags = 0;
  avr_ioctl(avr, AVR_IOCTL_UART_GET_FLAGS('0'), &flags);
  flags &= ~AVR_UART_FLAG_STDIO;
  avr_ioctl(avr, AVR_IOCTL_UART_SET_FLAGS('0'), &flags);
  avr_irq_register_notify(avr_io_getirq(avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_OUTPUT), uartOut, NULL);
  avr_irq_register_notify(avr_io_getirq(avr, AVR_IOCTL_IOPORT_GETIRQ('B'), 5), ledHook, NULL);
  avr_irq_register_notify(avr_io_getirq(avr, AVR_IOCTL_IOPORT_GETIRQ('D'), 4), pd4Hook, NULL);

  pin('D', 2, 1);                  // nothing on pin 2: the pull-up holds it high
  volts(0, 2500); volts(1, 1000);
  runMs(50);
  expect("starts", "READY uno fg_link 2");
  expect("reports the wire at start (lesson 3)", "WIRE 0");

  printf("-- line_link 1 commands, as the board lessons send them\n");
  step("HELLO", 5, "UNO fg_link 2");
  step("led 1", 5, "OK LED 1");
  check("the L light is on", ledState == 1);
  step("READ A0", 5, "A0 51");                     // 2.5 V of 5 V: 511 or 512
  mark = outLen; pin('D', 2, 0); runMs(40); expect("a wire joins pin 2 to GND (unasked)", "WIRE 1");
  mark = outLen; pin('D', 2, 1); runMs(40); expect("the wire is let go", "WIRE 0");

  printf("-- refusals that teach\n");
  step("PWM 7 100", 5, "ERR PWM 7 100 dims only on pins 3 5 6 9 10 11");
  step("READ 0", 5, "pins 0 and 1 carry the USB serial line");
  step("WRITE 22 1", 5, "no such pin");
  step("FLY 3", 5, "ERR FLY 3 unknown command");
  step("THIS LINE IS FAR TOO LONG FOR THE BOARD TO KEEP IN ITS SMALL MEMORY, ON PURPOSE", 10, "line too long");
  step("SERVO 9 90", 5, "OK SERVO 9 90");
  step("PWM 10 50", 15, "Timer1");
  step("TONE 8 440", 5, "OK TONE 8 440");
  step("PWM 3 10", 15, "Timer2");
  step("NOTONE 8", 5, "OK NOTONE 8");
  step("PWM 3 10", 5, "OK PWM 3 10");

  printf("-- the board notices for itself\n");
  step("WATCH 4", 5, "PIN 4 1");
  mark = outLen; pin('D', 4, 0); runMs(40); expect("pin 4 pressed, reported unasked", "PIN 4 0");
  mark = outLen; pin('D', 4, 1); runMs(5); pin('D', 4, 0); runMs(40);
  check("a 5 ms bounce is not reported", strstr(out + mark, "PIN 4 1") == NULL);
  step("WATCH A1 10", 5, "A1 20");                 // 1 V: 204 or 205
  mark = outLen; volts(1, 3000); runMs(60); expect("A1 moves to 3 V, reported unasked", "A1 61");
  mark = outLen; volts(1, 3020); runMs(60);
  check("a change smaller than the step is not reported", strstr(out + mark, "A1") == NULL);
  step("UNWATCH A1", 5, "OK UNWATCH A1");

  printf("-- helpers that need exact timing\n");
  step("STEP 4 5 6 7 6 2", 40, "DONE STEP");
  check("the stepper pins moved", pd4Changes > 2);
  step("COUNT 3 ON", 5, "OK COUNT 3 ON");
  for (int i = 0; i < 5; i++) { pin('D', 3, 1); runMs(1); pin('D', 3, 0); runMs(1); }
  step("COUNT 3 ?", 5, "COUNT 3 5");
  step("PULSE 7 6", 60, "CM 7 -1");               // nothing echoes in the emulator
  step("DHT 5", 60, "no reply from a DHT11");
  step("SHIFT 10 11 12 170 85", 10, "OK SHIFT 2");
  step("I2C W 39 0", 80, "ERR I2C W 39 0");        // no device: refused, and the board lives on
  step("HELLO", 5, "UNO fg_link 2");
  step("STOP", 5, "OK STOP");
  mark = outLen; pin('D', 2, 0); runMs(40);
  check("after STOP, pin 2 no longer reports a wire", strstr(out + mark, "WIRE") == NULL);

  printf("\n%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
