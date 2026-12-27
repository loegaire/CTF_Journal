import sys, glob, os, wave
import numpy as np
from faster_whisper import WhisperModel
mname=sys.argv[1]
files=sys.argv[2:]
d=glob.glob(os.path.expanduser(f'~/.cache/huggingface/hub/models--Systran--faster-whisper-{mname}/snapshots/*/'))[0]
m=WhisperModel(d, device='cpu', compute_type='int8')
def rd(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
    return x
for f in files:
    a=rd(f)
    segs,info=m.transcribe(a, beam_size=5, vad_filter=False, condition_on_previous_text=False, language='en')
    print('===',f, 'dur', round(info.duration,1))
    for s in segs:
        print(f'  [{s.start:5.1f}-{s.end:5.1f}] {s.text.strip()}  (p={s.avg_logprob:.2f}, nospeech={s.no_speech_prob:.2f})')
