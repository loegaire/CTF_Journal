import pathlib, subprocess
import build_bot
from arena import route

NAV=build_bot.NAVIGATE
# init progress registers
NAV=NAV.replace('''goto:
    mv s10, ra
    mv s2, a0
    mv s3, a1''','''goto:
    mv s10, ra
    li s8, 999
    li s9, 0
    mv s2, a0
    mv s3, a1''')
# insert stuck check after pose read
NAV=NAV.replace('''    lw s4, 0(sp)
    lw s5, 4(sp)
    lw s6, 8(sp)
    blt s4, s2, east''','''    lw s4, 0(sp)
    lw s5, 4(sp)
    lw s6, 8(sp)
    # Abandon a waypoint after 20 ticks without reducing Manhattan distance.
    sub t2, s4, s2
    srai t3, t2, 31
    xor t2, t2, t3
    sub t2, t2, t3
    sub t3, s5, s3
    srai t4, t3, 31
    xor t3, t3, t4
    sub t3, t3, t4
    add t2, t2, t3
    bge s8, t2, 7f
    addi s9, s9, 1
    li t3, 20
    blt s9, t3, 8f
    jr s10
7:
    mv s8, t2
    li s9, 0
8:
    blt s4, s2, east''')
assert 'Abandon a waypoint' in NAV
PAYLOAD='''

.globl konig_payload_for_k_is_move_safe
konig_payload_for_k_is_move_safe:
    li a0, 1
    ret
'''
def make_source(points,heal=True):
    text='''# route
.text
.option norvc
.option norelax
.globl _start
_start:
'''
    text+=build_bot.HEADER.split('_start:\n',1)[1]
    for i,(x,y) in enumerate(points):
        if i==7: text+='\n    # probe/retry\nexpansion:\n'
        text+=f'    li a0, {x}\n    li a1, {y}\n    call goto\n'
    text+='    j expansion\n'+NAV
    if heal: text=text.replace('2:\n    mv a0, sp','2:\n    call k_heal\n    mv a0, sp')
    text+=PAYLOAD
    return text
def build(points,name,heal=True):
    pathlib.Path(name+'.s').write_text(make_source(points,heal))
    subprocess.run(['clang','--target=riscv32','-march=rv32im','-mabi=ilp32','-c',name+'.s','-o',name+'.o'],check=True)
    subprocess.run(['riscv64-linux-gnu-ld','-m','elf32lriscv','--no-relax','-Ttext=0x10000','-e','_start',name+'.o','libstub.o','-o',name+'.elf'],check=True)
    subprocess.run(['riscv64-linux-gnu-objcopy','-O','binary','--only-section=.text',name+'.elf',name+'.bin'],check=True)
    return name+'.bin'
