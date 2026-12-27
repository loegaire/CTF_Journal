# Local stand-ins for König.io library calls. Each forwards to a harness ecall.
.text
.option norvc
.globl k_heal
k_heal:
    li a7, 100
    ecall
    ret
.globl k_player_info
k_player_info:
    li a7, 101
    ecall
    ret
.globl k_find_home
k_find_home:
    li a7, 102
    ecall
    ret
.globl k_find_nearest_tail
k_find_nearest_tail:
    li a7, 103
    ecall
    ret
.globl k_is_move_safe
k_is_move_safe:
    li a7, 104
    ecall
    ret
