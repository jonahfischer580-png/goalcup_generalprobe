#!/bin/sh
# Compiles the game for RV32IM and writes the plain memory image the page loads.
set -e
cd "$(dirname "$0")"; mkdir -p ../.cache ../public/game
clang --target=riscv32 -march=rv32im -mabi=ilp32 -O2 -Wall -Wextra -ffreestanding -fno-builtin -nostdlib -fuse-ld=lld -mno-relax -static -T link.ld head.S mood.c -o ../.cache/mood.elf
llvm-objcopy -O binary ../.cache/mood.elf ../public/game/mood.bin
ls -l ../public/game/mood.bin
