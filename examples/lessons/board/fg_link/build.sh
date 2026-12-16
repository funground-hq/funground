#!/bin/sh
# Compiles fg_link for the Arduino Uno (ATmega328P) and runs its tests on an emulated chip (simavr).
# Needs: avr-gcc, avr-libc, gcc, libelf-dev, make, git (on Ubuntu: apt-get install gcc-avr avr-libc libelf-dev).
# The Arduino core, the Servo library and simavr are fetched once into .cache/ beside this script.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
K="$HERE/.cache"; mkdir -p "$K/o"
[ -d "$K/core" ]   || git clone -q --depth 1 https://github.com/arduino/ArduinoCore-avr "$K/core"
[ -d "$K/servo" ]  || git clone -q --depth 1 https://github.com/arduino-libraries/Servo "$K/servo"
[ -d "$K/simavr" ] || git clone -q --depth 1 https://github.com/buserror/simavr "$K/simavr"
[ -f "$K/simavr/simavr/obj-"*/libsimavr.a ] 2>/dev/null || make -s -C "$K/simavr/simavr" RELEASE=1 libsimavr >/dev/null
C=$K/core/cores/arduino; V=$K/core/variants/standard; W=$K/core/libraries/Wire/src; SV=$K/servo/src; O=$K/o
FL="-mmcu=atmega328p -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_UNO -DARDUINO_ARCH_AVR -Os -ffunction-sections -fdata-sections -flto -I$C -I$V -I$W -I$W/utility -I$SV"
CXX="-std=gnu++11 -fno-exceptions -fno-threadsafe-statics"
if [ ! -f "$O/core.done" ]; then
  for f in $C/*.c $W/utility/twi.c; do avr-gcc $FL -std=gnu11 -w -c $f -o $O/$(basename $f).o; done
  for f in $C/*.cpp $W/Wire.cpp $SV/avr/Servo.cpp; do avr-g++ $FL $CXX -w -c $f -o $O/$(basename $f).o; done
  for f in $C/*.S; do avr-gcc $FL -x assembler-with-cpp -c $f -o $O/$(basename $f).o; done
  touch "$O/core.done"
fi
cp "$HERE/fg_link/fg_link.ino" "$O/fg_link.cpp"
avr-g++ $FL $CXX -Wall -Wextra -c "$O/fg_link.cpp" -o "$O/fg_link.o"
avr-gcc -mmcu=atmega328p -Os -flto -fuse-linker-plugin -Wl,--gc-sections $O/*.o -o "$O/fg_link.elf" -lm
avr-objcopy -O ihex -R .eeprom "$O/fg_link.elf" "$HERE/fg_link/fg_link.hex"
avr-size -C --mcu=atmega328p "$O/fg_link.elf" | grep -E "Program|Data"
S=$K/simavr/simavr
gcc -O1 -I$S/sim -o "$O/harness" "$HERE/test/harness.c" $S/obj-*/libsimavr.a -lelf -lm
"$O/harness" "$O/fg_link.elf"
