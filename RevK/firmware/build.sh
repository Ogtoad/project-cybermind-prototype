#!/bin/bash
set -eu
cd "$(dirname "$0")"
: "${T4:?set T4 to the folder containing avr and tools from PJRC}"
core=$T4/avr/cores/teensy4
spi=$T4/avr/libraries/SPI
export PATH="$T4/tools/arm/bin:$PATH"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cpu="-mthumb -mcpu=cortex-m7 -mfloat-abi=hard -mfpu=fpv5-d16"
export flags="$cpu -O2 -ffunction-sections -fdata-sections -nostdlib -D__IMXRT1062__ -DTEENSYDUINO=161 -DARDUINO=10819 -DARDUINO_TEENSY41 -DF_CPU=600000000 -DUSB_SERIAL -DLAYOUT_US_ENGLISH"
export cpp="-std=gnu++17 -fno-exceptions -fno-rtti -fno-threadsafe-statics -felide-constructors -Wno-psabi"
export tmp core spi
printf '%s\0' "$core"/*.cpp "$core"/*.c "$core"/*.S "$spi/SPI.cpp" | xargs -0 -P 5 -n1 bash -c '
 case "$1" in *.cpp) cc="arm-none-eabi-g++ $cpp";; *) cc=arm-none-eabi-gcc;; esac
 $cc $flags -I"$core" -I"$spi" -c "$1" -o "$tmp/${1##*/}.o"
' _
arm-none-eabi-ar rcs "$tmp/core.a" "$tmp"/*.o
mkdir -p ../build
for mode in 0 1 2;do
 arm-none-eabi-g++ $flags $cpp -I"$core" -I"$spi" -DMODE=$mode -DRATE=${RATE:-2000} -c main.cpp -o "$tmp/app.o"
 arm-none-eabi-gcc $cpu -O2 -Wl,--gc-sections,--relax -T"$core/imxrt1062_t41.ld" -o "$tmp/fw.elf" "$tmp/app.o" "$tmp/core.a" -lm -lstdc++
 arm-none-eabi-size "$tmp/fw.elf"
 arm-none-eabi-objcopy -O ihex -R .eeprom "$tmp/fw.elf" ../build/afe48-${RATE:-2000}-$mode.hex
done
