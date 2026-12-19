ENTRY(reset)
MEMORY {
 FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 128K
}
SECTIONS {
 .vectors : { KEEP(*(.vectors)) } > FLASH
 .text : { *(.text*) *(.rodata*) } > FLASH
 .ARM.exidx : { *(.ARM.exidx*) } > FLASH
 .mutable : { *(.data*) *(.bss*) } > FLASH
 ASSERT(SIZEOF(.mutable) == 0, "Startup has no initialized RAM")
}
