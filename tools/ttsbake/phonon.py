import os, re, subprocess, time, soundfile as sf
from common import TEXTS, record, OUT
lst = subprocess.run(['ptts', '--list-voices'], capture_output=True, text=True).stdout
open(os.path.join(OUT, 'phonon_voices.txt'), 'w').write(lst)
rows = [l.split('\t') for l in lst.splitlines() if l.count('\t') >= 3 and l.split('\t')[1] == 'en']
def pick(*words, male=None):
    for r in rows:
        d = r[3].lower()
        if all(w in d for w in words) and (male is None or (male == ('female' not in d and 'girl' not in d and 'woman' not in d))):
            if r[0] not in chosen: return r[0]
chosen = []
for want in [('british', 'man'), ('british', 'male'), ('narrat',), ('storyt',), ('deep',), ('british',), ('calm',), ('warm',)]:
    v = pick(*want)
    if v: chosen.append(v)
    if len(chosen) >= 5: break
print('chosen', chosen)
for v in chosen:
    desc = next(r[3] for r in rows if r[0] == v)
    with open(os.path.join(OUT, 'results.txt'), 'a') as f: f.write(f'   Phonon voice {v}: {desc}\n')
    for k, t in TEXTS.items():
        f = f'/tmp/ph_{v}_{k}.wav'; t0 = time.time()
        r = subprocess.run(['ptts', '--lang', 'en', '--voice', v, t, '-o', f], capture_output=True, text=True)
        if r.returncode: print('voice', v, 'failed', r.stderr[-300:]); break
        a, sr = sf.read(f); record('Phonon31m', v, k, a, sr, time.time() - t0)
