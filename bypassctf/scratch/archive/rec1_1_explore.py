import json
d=json.load(open('scratch/archive/folio01.json'))
c=d['cryptograms'][1]
print('keys',list(c.keys()))
print('sha?',c.get('answer_sha256'))
obs={o['name']:o['json'] for o in c['observations']}
cap=obs['capture.json']; cal=obs['codebook-calibration.json']
print('planes',cap['planes'])
print('bits len',len(cap['bits']),'word_count',cap['word_count'],'7*wc',7*cap['word_count'])
print('training len',len(cal['training']),'first',cal['training'][:5])
print('plane_tags',cal['plane_tags'])
