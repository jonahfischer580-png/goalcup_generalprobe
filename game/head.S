# The first words of the program. The page reads them to find the picture, the colours and the game state.
  .section .head, "ax"
  .globl _start
_start:
  j 1f
  .word 0x446f6f6d      # "mooD"
  .word code_end
  .word screen
  .word palette
  .word state
1: li sp, 0x80000       # top of 512 KB
  call main
2: j 2b
