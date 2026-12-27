import sys, time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/agents/omp1')
import numpy as np
from note16_screen2 import simulate, fastcheck, grid
t0=time.time(); gb=(0,None)
for rule in ['R1','R2','R3','R4','R5','R6','R7','R8','R9','R10']:
  for dm in ['floor','trunc']:
    for sh in (-1,0,1):
        X,V=simulate(rule,dm,1,-1,sh)
        for nm,Z in (('X',X),('V',V)):
            b=fastcheck(Z)
            if b[0]>gb[0] or b[0]>=20:
                gb=(b[0],(rule,dm,sh,nm,b[1])); print('BEST',gb,flush=True)
print('DONE',gb,round(time.time()-t0,1),flush=True)
