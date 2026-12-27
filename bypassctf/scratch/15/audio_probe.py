import struct, sys
import numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
print("sr", sr, "shape", x.shape, "dtype", x.dtype)
L = x[:,0].astype(np.float64)
R = x[:,1].astype(np.float64) if x.ndim > 1 else L
print("L==R:", np.array_equal(x[:,0], x[:,1]), "maxdiff", np.abs(L-R).max())
print("min/max/mean/std L:", L.min(), L.max(), L.mean(), L.std())
# amplitude envelope per 100 samples
n = len(L)
win = 100
env = np.sqrt(np.mean(L[:n//win*win].reshape(-1,win)**2, axis=1))
print("env len", len(env), "min/max", env.min(), env.max())
print("first 200 env:", np.round(env[:200],1))
# nonzero regions
nz = np.abs(L) > 1
# first/last nonzero
print("first nonzero", np.argmax(nz), "last nonzero", n-1-np.argmax(nz[::-1]))
# histogram of env
print("env quantiles", np.quantile(env, [0,0.01,0.05,0.1,0.25,0.5,0.75,0.9,0.99,1]))
