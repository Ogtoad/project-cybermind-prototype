#!/bin/sh
set -eu
for mode in 0 1 2; do
 zig cc -target thumb-freestanding-eabi -mcpu=cortex_m7 -DMODE=$mode -std=gnu11 -O3 -Wall -Wextra -Werror -fno-stack-protector -ffreestanding -nostdlib -Wl,-e,reset -T link.ld board.c -o mode$mode.elf
 zig cc -target thumb-freestanding-eabi -mcpu=cortex_m7 -DMODE=$mode -std=gnu11 -O3 -Wall -Wextra -Werror -fno-stack-protector -ffreestanding -nostdlib -Wl,-e,reset -T link.ld board.c -DSTREAM -o stream$mode.elf
done
