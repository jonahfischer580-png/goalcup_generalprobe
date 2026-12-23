ENTRY(_start)
SECTIONS {
  . = 0;
  .text : { KEEP(*(.head)) *(.text .text.*) }
  . = ALIGN(4); code_end = .;
  .rodata : { *(.rodata .rodata.* .srodata .srodata.*) }
  .data : { *(.data .data.* .sdata .sdata.*) }
  .bss (NOLOAD) : { *(.bss .bss.* .sbss .sbss.* COMMON) }
  /DISCARD/ : { *(.comment) *(.note*) *(.riscv.attributes) *(.eh_frame*) }
}
