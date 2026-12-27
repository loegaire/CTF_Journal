.section .text
.code16
.global _start
_start:
    cli
    xorw %ax, %ax
    movw %ax, %ds

    inb $0x92, %al            # KVM starts with A20 masked; TCG does not
    andb $0xfe, %al           # bit 0 is a reset request, not part of A20
    orb $0x02, %al
    outb %al, $0x92

    movw $0xffff, %ax         # 0xffff:0x0010 == physical 0x100000
    movw %ax, %ds
    movw $0x10, %si           # keep the offset within the real-mode limit
    movw $0x3f8, %dx          # COM1 data register
    movw $0x100, %cx          # bounded output if the file has no NUL

1:
    movb (%si), %al
    incw %si
    outb %al, %dx
    testb %al, %al
    jz 2f
    loop 1b

2:
    hlt
    jmp 2b
