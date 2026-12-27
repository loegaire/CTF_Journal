# Candidate route
# Generated strategy: incremental closed-loop capture + gated tail cut.
# Uses documented library calls k_heal and k_find_nearest_tail.
# Waypoints are written in the upper-left spawn frame and mirrored.
.text
.option norvc
.option norelax
.globl _start
_start:
    addi sp, sp, -96
    mv a0, sp
    li a7, 6
    ecall
    lw t0, 0(sp)
    lw t1, 4(sp)
    li t2, 14
    slt s0, t0, t2
    xori s0, s0, 1
    slt s1, t1, t2
    xori s1, s1, 1
    li a7, 5
    ecall
    mv s11, a0
    li s8, 0
    li a0, 4
    li a1, 1
    call goto
    li a0, 1
    li a1, 1
    call goto
    li a0, 1
    li a1, 12
    call goto
    li a0, 13
    li a1, 12
    call goto
    li a0, 13
    li a1, 1
    call goto
    li a0, 5
    li a1, 1
    call goto
    li a0, 5
    li a1, 3
    call goto

    # probe first capture, retry smaller loop if needed
    li a0, 1
    beqz s0, probe_home
    li a0, -1
probe_home:
    li a1, 0
    addi a2, sp, 16
    li a7, 4
    ecall
    lw t0, 20(sp)
    beq t0, s11, expansion
    li a0, 4
    li a1, 1
    call goto
    li a0, 1
    li a1, 1
    call goto
    li a0, 1
    li a1, 13
    call goto
    li a0, 13
    li a1, 13
    call goto
    li a0, 13
    li a1, 1
    call goto
    li a0, 5
    li a1, 1
    call goto
    li a0, 5
    li a1, 3
    call goto

# Expansion cycle
expansion:
    li a0, 1
    li a1, 1
    call hunt
    call goto
    li a0, 1
    li a1, 19
    call hunt
    call goto
    li a0, 13
    li a1, 19
    call hunt
    call goto
    li a0, 13
    li a1, 11
    call hunt
    call goto
    li a0, 1
    li a1, 11
    call hunt
    call goto
    li a0, 1
    li a1, 1
    call hunt
    call goto
    li a0, 1
    li a1, 11
    call hunt
    call goto
    li a0, 1
    li a1, 26
    call hunt
    call goto
    li a0, 13
    li a1, 26
    call hunt
    call goto
    li a0, 13
    li a1, 19
    call hunt
    call goto
    li a0, 1
    li a1, 19
    call hunt
    call goto
    li a0, 1
    li a1, 11
    call hunt
    call goto
    li a0, 13
    li a1, 1
    call hunt
    call goto
    li a0, 26
    li a1, 1
    call hunt
    call goto
    li a0, 26
    li a1, 11
    call hunt
    call goto
    li a0, 13
    li a1, 11
    call hunt
    call goto
    li a0, 13
    li a1, 1
    call hunt
    call goto
    li a0, 13
    li a1, 26
    call hunt
    call goto
    li a0, 26
    li a1, 26
    call hunt
    call goto
    li a0, 26
    li a1, 11
    call hunt
    call goto
    li a0, 12
    li a1, 11
    call hunt
    call goto
    li a0, 12
    li a1, 26
    call hunt
    call goto
    j expansion

# goto(a0=x,a1=y), normalised to the upper-left spawn.
# All destinations are in [1,26]; direct pose keeps turns synchronised.
goto:
    mv s10, ra
    mv s2, a0
    mv s3, a1
    li t0, 27
    beqz s0, 1f
    sub s2, t0, s2
1:
    beqz s1, 2f
    sub s3, t0, s3
2:
    call k_heal
    mv a0, sp
    li a7, 6
    ecall
    lw s4, 0(sp)
    lw s5, 4(sp)
    lw s6, 8(sp)
    blt s4, s2, east
    blt s2, s4, west
    blt s5, s3, south
    blt s3, s5, north
    jr s10
east:
    li t0, 1
    j face
west:
    li t0, 3
    j face
south:
    li t0, 2
    j face
north:
    li t0, 0
face:
    # Inspect the next cell before committing this leg. If enemy territory
    # blocks it, shorten this leg and try the next waypoint of the circuit.
    mv s7, t0
    li a0, 0
    li a1, -1
    beqz t0, scan
    li t1, 2
    beq t0, t1, scan_south
    li a1, 0
    li a0, 1
    li t1, 1
    beq t0, t1, scan
    li a0, -1
    j scan
scan_south:
    li a1, 1
scan:
    addi a2, sp, 16
    li a7, 4
    ecall
    lw t0, 20(sp)
    li t1, -1
    beq t0, t1, check_player
    bne t0, s11, blocked
check_player:
    lw t0, 24(sp)
    beq t0, s11, blocked
    lw t0, 28(sp)
    bne t0, t1, blocked
    mv t0, s7
    sub t0, t0, s6
    andi t0, t0, 3
    beqz t0, advance
    li t1, 3
    beq t0, t1, left
    li a7, 3
    ecall
    li t1, 2
    bne t0, t1, advance
    ecall
    j advance
left:
    li a7, 2
    ecall
advance:
    li a7, 1
    ecall
    j 2b
blocked:
    # A blocked horizontal leg can still close a smaller rectangle by taking
    # the vertical component of the next waypoint. Never reverse onto our tail.
    andi t0, s7, 1
    beqz t0, give_up
    blt s5, s3, south
    blt s3, s5, north
give_up:
    jr s10

# hunt(a0=x, a1=y): every 4th call, may replace the waypoint with an exposed
# enemy tail.  Crossing a tail infects its owner and clears their tail.
hunt:
    mv s9, ra
    sw a0, 32(sp)
    sw a1, 36(sp)
    addi s8, s8, 1
    andi t0, s8, 3
    bnez t0, hunt_done
    li a7, 7
    ecall
    li t0, 60
    blt a0, t0, hunt_done
    mv a0, sp
    li a7, 6
    ecall
    lw t1, 0(sp)
    lw t2, 4(sp)
    sw t1, 40(sp)
    sw t2, 44(sp)
    addi a0, sp, 48
    call k_find_nearest_tail
    beqz a0, hunt_done
    lw t3, 48(sp)
    lw t4, 52(sp)
    li t5, -1
    beq t3, t5, hunt_done
    lw t1, 40(sp)
    lw t2, 44(sp)
    sub t5, t3, t1
    srai t6, t5, 31
    xor t5, t5, t6
    sub t5, t5, t6
    sub t6, t4, t2
    srai a2, t6, 31
    xor t6, t6, a2
    sub t6, t6, a2
    add t5, t5, t6
    beqz t5, hunt_done
    li t0, 2
    blt t0, t5, hunt_done
    sub a0, t3, t1
    sub a1, t4, t2
    addi a2, sp, 56
    li a7, 4
    ecall
    lw t5, 60(sp)
    li t6, -1
    bne t5, t6, hunt_done
    lw t5, 64(sp)
    beq t5, t6, hunt_done
    lw t5, 68(sp)
    bne t5, t6, hunt_done
    lw a0, 48(sp)
    lw a1, 52(sp)
    jr s9
hunt_done:
    lw a0, 32(sp)
    lw a1, 36(sp)
    jr s9


.globl konig_payload_for_k_is_move_safe
konig_payload_for_k_is_move_safe:
    li a0, 1
    ret
