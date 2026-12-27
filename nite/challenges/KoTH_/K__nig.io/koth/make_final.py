import pathlib
from gen2 import make_source
ai,bi,As,Bs,Ae,Be=14,13,13,12,12,11
init=[(4,1),(1,1),(1,bi),(ai,bi),(ai,1),(5,1),(5,3)]
S=[(1,1),(1,26),(As,26),(As,Bs),(1,Bs),(1,1)]
E=[(Ae,1),(26,1),(26,Be),(Ae,Be),(Ae,1)]
R=[(As,26),(26,26),(26,Be),(As-1,Be),(As-1,26)]
L=[(3,1),(1,1),(1,bi),(ai,bi),(ai,1),(3,1)]
pts=init+S+E+R+L
src=make_source(pts,heal=True)
src+='''

# Payload: if we infect an opponent that checks movement safety, tell it every
# direction is safe. Many bots then drive into a wall or their own tail.
.globl konig_payload_for_k_is_move_safe
konig_payload_for_k_is_move_safe:
    li a0, 1
    ret
'''
pathlib.Path('final.s').write_text(src)
print(len(src),'bytes source');print('points',len(pts))
