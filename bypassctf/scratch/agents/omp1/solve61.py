#!/usr/bin/env python3
import json, wave, math, numpy as np

meta=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_meta.json"))
reg=meta["register"]
SR=reg["sample_rate"]; SF=reg["symbol_frames"]; spp=reg["symbols_per_page"]
pages=reg["page_count"]
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
total_symbols=pages*spp
start=n-total_symbols*SF
seg=z[start:start+total_symbols*SF]
arr=seg.reshape(total_symbols, SF)
ph=np.unwrap(np.angle(arr), axis=1)
tt=np.arange(SF, dtype=np.float64)
t_mean=tt.mean(); t_var=((tt-t_mean)**2).sum()
slope=((tt-t_mean)*(ph-ph.mean(axis=1,keepdims=True))).sum(axis=1)/t_var
d2=(ph[:,2:]-2*ph[:,1:-1]+ph[:,:-2]).mean(axis=1)
b_est=d2*96*SR/(2*math.pi*250)
t_mean_f=(SF-1)/2
a_est=(slope - 2*math.pi*250*b_est*(t_mean_f-0.5)/96/SR)*SR/(2*math.pi)
a_est=(a_est-700)/320
print("a_est:", round(a_est.min(),3), round(a_est.max(),3), "b_est:", round(b_est.min(),3), round(b_est.max(),3))
A=np.round(a_est).astype(int)%16
B=np.round(b_est).astype(int)%17
sym=A*17+B
np.save("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_syms.npy", sym)
print("sym range:", sym.min(), sym.max(), "first 40:", sym[:40])
