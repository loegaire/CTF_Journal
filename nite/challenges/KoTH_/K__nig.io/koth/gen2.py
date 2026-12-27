import pathlib, subprocess
from arena import route
import build_bot

def make_source(points, retry=None, heal=False):
    text='# Candidate route\n'+build_bot.HEADER
    for i,(x,y) in enumerate(points):
        if i==7:
            text+='''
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
'''
            rp = retry or route(13,13,2)[:7]
            for fx,fy in rp:
                text+=f'    li a0, {fx}\n    li a1, {fy}\n    call goto\n'
            text+='\n# Expansion cycle\nexpansion:\n'
        text+=f'    li a0, {x}\n    li a1, {y}\n    call goto\n'
    nav=build_bot.NAVIGATE
    if heal:
        nav=nav.replace('2:\n    mv a0, sp','2:\n    call k_heal\n    mv a0, sp')
    text+='    j expansion\n'+nav
    return text

def build(points, name='cand', retry=None, heal=False):
    s=pathlib.Path(name+'.s'); s.write_text(make_source(points,retry,heal))
    subprocess.run(['clang','--target=riscv32','-march=rv32im','-mabi=ilp32','-c',str(s),'-o',name+'.o'],check=True)
    subprocess.run(['riscv64-linux-gnu-ld','-m','elf32lriscv','--no-relax','-Ttext=0x10000','-e','_start',name+'.o','libstub.o','-o',name+'.elf'],check=True)
    subprocess.run(['riscv64-linux-gnu-objcopy','-O','binary','--only-section=.text',name+'.elf',name+'.bin'],check=True)
    return name+'.bin'
