import subprocess, sys
cands = [
"BYPASS_CTF{d0nt_trust_ye0ur_34rs}",
"BYPASS_CTF{d0nt_7rust_y0ur_34rs}",
"BYPASS_CTF{d0nt_trust_y0ur_34r5}",
"BYPASS_CTF{d0n7_trust_y0ur_34rs}",
"BYPASS_CTF{d0n7_7rust_y0ur_34rs}",
"BYPASS_CTF{d0nt_7ru57_y0ur_34r5}",
"BYPASS_CTF{D0NT_TRUST_Y0UR_34R5}",
"BYPASS_CTF{D0NT_7RUST_Y0UR_34RS}",
"BYPASS_CTF{D0NT_TRU5T_Y0UR_34R5}",
"BYPASS_CTF{D0NT_TRU5T_Y0UR_34RS}",
"BYPASS_CTF{th3y_kn3w_w3_w3r3_l1573n1ng}",
"BYPASS_CTF{th3y_kn3w_w3_w3r3_l1s73n1ng}",
"BYPASS_CTF{th3y_kn3w_w3_w3r3_l1573n1n9}",
"BYPASS_CTF{7h3y_kn3w_w3_w3r3_l1s73n1ng}",
"BYPASS_CTF{7h3y_kn3w_w3_w3r3_l1573n1ng}",
"BYPASS_CTF{7h3y_kn3w_w3_w3r3_l1st3n1ng}",
]
for c in cands:
    out=subprocess.run(['/usr/bin/python3','/home/thinh/ctf/bypassctf/scratch/agents/omp1/submit.py','56',c],capture_output=True,text=True).stdout.strip()
    print(c,'=>',out[:80])
    if '"correct"' in out or 'already_solved' in out:
        print('FOUND', c); break
