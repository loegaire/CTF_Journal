# König.io starter bot. Rules and ABI: /guide.
# Each tick you get 128 cycles. K_MOVE_FORWARD ends your tick (one move per
# tick); turns do not. Only .text is allowed: no .data/.rodata/.bss.
# Check locally (clang 19):
#   clang --target=riscv32 -march=rv32im -mabi=ilp32 -c -I . bot.s -o bot.o
# Linked at 0x10000; execution starts at the first instruction.
# SP starts at the top of the stack.
.include "shared.inc" # other includes are not allowed
.text
.option norvc
.globl _start
_start:
loop:
    addi a0, zero, REL_AHEAD
    call k_is_move_safe
    beq a0, zero, turn_right
    addi a7, zero, K_MOVE_FORWARD
    ecall
    jal zero, loop
turn_right:
    addi a7, zero, K_TURN_RIGHT
    ecall
    jal zero, loop

# Optional: define one payload in this file to replace a shared function
# when another player is infected by you. A second payload is rejected.
# The payload gets the victim's original arguments in a0-a2 and the victim's
# x, y and id in a3, a4, a5; its a0/a1 become the victim's results. Budget
# 128 cycles; a fault or overrun cures the victim.
# This example makes is_move_safe return false. Remove this symbol to submit
# a bot without a payload.
# Registers and stack persist during one victim's infection, but sp resets to
# the stack top on each call. New infections start fresh; victim memory is private.
# Payload cycles plus the replaced call's extra cost are charged to the victim.
.globl konig_payload_for_k_is_move_safe
konig_payload_for_k_is_move_safe:
    addi a0, zero, 0
    ret

