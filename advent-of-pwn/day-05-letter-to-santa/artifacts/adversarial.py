from ctypes import byref, c_size_t
from pathlib import Path
import os
import random
import numpy as np
from llama_cpp import Llama, llama_state_load_file, llama_token

ROOT = Path(__file__).resolve().parents[1]
random.seed(int(os.environ.get("SEED", "12648430")))
m = Llama(model_path=str(ROOT/'santa.gguf'), n_ctx=1024, n_threads=4, n_threads_batch=4, n_batch=512, n_ubatch=128, n_gpu_layers=0, logits_all=True, verbose=False)
a=(llama_token*1024)(); n=c_size_t(); assert llama_state_load_file(m.ctx,str(ROOT/'santa.session').encode(),a,len(a),byref(n))
prefix=a[:n.value]
suffix=m.tokenize('<|im_end|>\n<|im_start|>assistant\n'.encode(),add_bos=False,special=True)
target=[548,58483,52244,5658,m.token_eos()]
cache={}

def evaluate(tokens):
    key=tuple(tokens)
    if key in cache: return cache[key]
    try:
        text=m.detokenize(list(tokens)).decode('utf-8')
    except UnicodeDecodeError:
        return (-1e6,[],[])
    if m.tokenize(text.encode(),add_bos=False)!=list(tokens):
        return (-1e6,[],[])
    full=prefix+list(tokens)+suffix+target
    m.reset(); m.eval(full)
    pos=len(prefix)+len(tokens)+len(suffix)
    scores=[]
    tops=[]
    for j,t in enumerate(target):
        logits=m.scores[pos+j-1]
        score=float(logits[t]-np.log(np.exp(logits-logits.max()).sum())-logits.max())
        scores.append(score)
        tops.append(int(np.argmax(logits)==t))
    result=(sum(tops) * 100 + sum(scores),scores,tops)
    cache[key]=result
    return result

def show(tokens,result):
    text=m.detokenize(list(tokens)).decode('utf-8','replace')
    print(f'{result[0]:.3f} {result[1]} top={result[2]} {text!r}',flush=True)

best=m.tokenize(" caregiverette\x1cinct reqIFTsystem жовт reason".encode(),add_bos=False)
best_result=evaluate(best)
show(best,best_result)
for iteration in range(1,3001):
    candidates=[best]
    for _ in range(31):
        candidate=best.copy()
        pos=random.randrange(len(candidate))
        if random.random()<0.8:
            candidate[pos]=random.randrange(m.n_vocab())
        else:
            candidate[pos]=random.choice([548,58483,52244,5658,45133,2909,24131,6423,4112,1014,1861,12874])
        candidates.append(candidate)
    scored=[(evaluate(c)[0],c,evaluate(c)) for c in candidates]
    scored.sort(key=lambda x:x[0],reverse=True)
    if scored[0][0]>best_result[0]:
        _,best,best_result=scored[0]
        print('iteration',iteration,flush=True)
        show(best,best_result)
        if all(best_result[2]):
            print('FOUND',repr(m.detokenize(best).decode('utf-8','replace')),flush=True)
            print('TOKENS',best,flush=True)
            generated=m.create_completion(prompt=prefix+best+suffix,max_tokens=128,temperature=0,top_k=1)
            print('GENERATED',repr(generated['choices'][0]['text']),flush=True)
            break
    if iteration%25==0:
        for _ in range(4):
            best[random.randrange(len(best))]=random.randrange(m.n_vocab())
        best_result=evaluate(best)
        print('perturb',iteration,'best',best_result[0],flush=True)
        show(best,best_result)
    if iteration%250==0:
        print('progress',iteration,'best',best_result[0],flush=True)
