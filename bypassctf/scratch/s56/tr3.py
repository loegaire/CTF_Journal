import sys, glob, os, wave
import numpy as np
from faster_whisper import WhisperModel
mdir=sys.argv[1]; prompt=sys.argv[2]; files=sys.argv[3:]
m=WhisperModel(mdir, device='cpu', compute_type='int8')
for f in files:
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
    segs,info=m.transcribe(a, beam_size=5, vad_filter=False, condition_on_previous_text=False, initial_prompt=prompt)
    print('===',f)
    for s in segs:
        print(f'  [{s.start:5.1f}-{s.end:5.1f}] {s.text.strip()} (p={s.avg_logprob:.2f}, ns={s.no_speech_prob:.2f})')
