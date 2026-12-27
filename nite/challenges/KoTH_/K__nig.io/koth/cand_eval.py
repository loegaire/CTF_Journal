import json, pathlib, subprocess, multiprocessing as mp
from arena import Game, frames, route
import build_bot

def gen(points, retry=None, out_s='cand.s', out_bin='cand.bin'):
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
    text+='    j expansion\n'+build_bot.NAVIGATE
    pathlib.Path(out_s).write_text(text)
    base=out_s[:-2]
    subprocess.run(['clang','--target=riscv32','-march=rv32im','-mabi=ilp32','-c',out_s,'-o',base+'.o'],check=True)
    subprocess.run(['riscv64-linux-gnu-ld','-m','elf32lriscv','--no-relax','-Ttext=0x10000','-e','_start',base+'.o','-o',base+'.elf'],check=True)
    subprocess.run(['riscv64-linux-gnu-objcopy','-O','binary','--only-section=.text',base+'.elf',out_bin],check=True)
    return out_bin

def eval_one(args):
    binpath, replay, seat = args
    from arena import Game, frames
    import dbgvm
    d=json.loads(pathlib.Path(replay).read_text())
    tr=frames(d)
    g=Game(); vm=dbgvm.VM(g,seat)
    vm.uc.mem_write(0x10000, pathlib.Path(binpath).read_bytes())
    for tick in range(1,281):
        moves=list(tr[tick]); moves[seat]=vm.step()
        if g.step(moves): break
    return dict(replay=replay,seat=seat,score=g.scores[seat],land=g.counts[seat],alive=g.alive[seat],all_scores=list(g.scores))

def evaluate(binpath, replays, workers=8):
    jobs=[(binpath,str(r),s) for r in replays for s in range(4)]
    with mp.Pool(workers) as pool:
        return pool.map(eval_one,jobs)

def summarize(res):
    by={}
    for r in res: by.setdefault(r['replay'],[]).append(r)
    wins=0; ranks=[]; scores=[]; lands=[]; alive=0
    for rep,rs in by.items():
        # each run has all_scores; our rank within that run
        for r in rs:
            s=r['all_scores']; rank=1+sum(1 for x in s if x>r['score'])
            wins+=rank==1; ranks.append(rank); scores.append(r['score']); lands.append(r['land']); alive+=r['alive']
    return dict(games=len(res),wins=wins,mean_rank=sum(ranks)/len(ranks),mean_score=sum(scores)/len(scores),mean_land=sum(lands)/len(lands),alive=alive)
